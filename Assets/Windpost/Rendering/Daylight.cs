using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class Daylight
    {
        readonly Camera eye;
        readonly Light sun;
        readonly Volume volume;
        readonly DepthOfField dof;
        readonly ColorAdjustments adjust;
        readonly Bloom bloom;
        readonly UniversalAdditionalCameraData pipeline;
        readonly Camera mirror;
        RenderTexture reflection;
        float lastHour=-1;
        public int Quality{get;private set;}
        public float Night{get;private set;}
        public bool Fog=true;
        public bool Indoors;
        public float TiltShift;
        public bool Reflecting=>mirror.enabled && reflection;
        public Camera Mirror=>mirror;

        public Daylight(Transform host,Camera eye,Light light,int quality)
        {
            this.eye=eye;
            sun=light;
            sun.type=LightType.Directional;
            sun.shadows=LightShadows.Soft;
            sun.shadowBias=.5f;
            sun.shadowNormalBias=.26f;
            sun.shadowNearPlane=.12f;
            RenderSettings.sun=sun;
            RenderSettings.ambientMode=AmbientMode.Flat;
            RenderSettings.skybox=Art.Finish("AlpineSky");
            eye.clearFlags=CameraClearFlags.Skybox;
            eye.nearClipPlane=.055f;
            eye.farClipPlane=304;
            eye.allowHDR=true;
            eye.allowMSAA=true;
            pipeline=eye.GetUniversalAdditionalCameraData();
            pipeline.renderPostProcessing=true;
            pipeline.renderShadows=true;
            pipeline.requiresColorTexture=false;
            pipeline.requiresDepthTexture=true;
            volume=Art.Node("Finish",host).gameObject.AddComponent<Volume>();
            volume.isGlobal=true;
            volume.priority=50;
            var profile=volume.profile=ScriptableObject.CreateInstance<VolumeProfile>();
            var tonemap=profile.Add<Tonemapping>(true);
            tonemap.mode.Override(TonemappingMode.ACES);
            adjust=profile.Add<ColorAdjustments>(true);
            adjust.saturation.Override(-5.65f);
            adjust.contrast.Override(1.1f);
            adjust.postExposure.Override(.26f);
            var lens=profile.Add<Vignette>(true);
            lens.intensity.Override(.129f);
            lens.smoothness.Override(.47f);
            bloom=profile.Add<Bloom>(true);
            bloom.threshold.Override(1.12f);
            bloom.intensity.Override(.195f);
            bloom.scatter.Override(.61f);
            dof=profile.Add<DepthOfField>(true);
            dof.mode.Override(DepthOfFieldMode.Bokeh);
            dof.focalLength.Override(102);
            dof.aperture.Override(5.6f);
            dof.gaussianMaxRadius.Override(.89f);
            dof.highQualitySampling.Override(true);
            mirror=Art.Node("Ripples",host).gameObject.AddComponent<Camera>();
            mirror.enabled=false;
            mirror.cameraType=CameraType.Game;
            mirror.nearClipPlane=.073f;
            mirror.farClipPlane=245;
            mirror.clearFlags=CameraClearFlags.Skybox;
            mirror.cullingMask=~((1<<4)|(1<<5)|(1<<8));
            mirror.allowHDR=false;
            mirror.allowMSAA=false;
            mirror.depth=eye.depth-2;
            var mirrorData=mirror.GetUniversalAdditionalCameraData();
            mirrorData.renderPostProcessing=false;
            mirrorData.renderShadows=false;
            mirrorData.requiresColorTexture=false;
            mirrorData.requiresDepthTexture=false;
            SetQuality(quality);
        }

        public void SetQuality(int q)
        {
            bool web=Application.platform==RuntimePlatform.WebGLPlayer;
            Quality=Clamp(q,0,web?1:2);
            if(Application.isPlaying)
            {
                int index=Quality==0 || web?0:1;
                if(QualitySettings.GetQualityLevel()!=index)QualitySettings.SetQualityLevel(index,true);
                QualitySettings.vSyncCount=1;
                Application.targetFrameRate=web?-1:90;
                QualitySettings.lodBias=Quality==2?.94f:Quality==1?.66f:.44f;
            }
            pipeline.renderPostProcessing=Quality>0;
            pipeline.antialiasing=Quality==2?AntialiasingMode.FastApproximateAntialiasing:AntialiasingMode.None;
            sun.shadowStrength=Quality==0?.68f:.87f;
            sun.shadows=Quality==0?LightShadows.Hard:LightShadows.Soft;
            if(!web && Quality>0)
            {
                int width=Quality==2?720:432;
                int height=Max(1,RoundToInt(width/Clamp(eye.aspect,.5f,3f)));
                if(!reflection || reflection.width!=width || reflection.height!=height)
                {
                    ReleaseReflection();
                    reflection=new RenderTexture(width,height,16,RenderTextureFormat.ARGB32) {
                        name="Lake reflection",useMipMap=false,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp
                    };
                    reflection.Create();
                    mirror.targetTexture=reflection;
                    Shader.SetGlobalTexture("_BayReflection",reflection);
                }
            }
            else ReleaseReflection();
        }

        void ReleaseReflection()
        {
            if(mirror)
            {
                mirror.enabled=false;
                mirror.targetTexture=null;
            }
            Shader.SetGlobalFloat("_MirrorEnabled",0);
            if(!reflection)return;
            reflection.Release();
            if(Application.isPlaying)Object.Destroy(reflection);
            else Object.DestroyImmediate(reflection);
            reflection=null;
        }

        public void Update(float hour,int season,int weather,float clock,float distance,bool walker,float overcast=-1)
        {
            float theta=(hour-6)*PI/12;
            float height=Sin(theta);
            float dusk=1-Field.Smooth(.07f,.56f,Abs(height));
            Night=1-Field.Smooth(-.24f,.133f,height);
            float wet=overcast>=0?overcast:weather==1?1:0;
            Vector3 lightDir=new Vector3(Cos(theta),Max(.145f,Abs(height)*1.19f),.46f).normalized;
            if(Abs(lastHour-hour)>.015f)
            {
                sun.transform.rotation=Quaternion.LookRotation(-lightDir);
                lastHour=hour;
            }
            sun.intensity=Lerp(1.39f-dusk*.16f,.285f,Night)*(1-wet*.6f);
            sun.color=Color.Lerp(Color.Lerp(new Color(1,.938f,.816f),new Color(1,.615f,.337f),dusk),new Color(.55f,.724f,1),Night);
            Color sky=Color.Lerp(Color.Lerp(new Color(.582f,.715f,.889f),new Color(.764f,.513f,.385f),dusk),new Color(.066f,.107f,.24f),Night);
            Color earth=Color.Lerp(new Color(.351f,.272f,.218f),new Color(.041f,.047f,.095f),Night);
            Color haze=Color.Lerp(Color.Lerp(new Color(.776f,1.006f,1.208f),new Color(1.32f,.623f,.33f),dusk),
                new Color(.054f,.089f,.225f),Night);
            Color blue=Color.Lerp(Color.Lerp(new Color(.083f,.37f,.763f),new Color(.226f,.24f,.474f),dusk),new Color(.008f,.017f,.061f),Night);
            if(wet>0)
            {
                sky=Color.Lerp(sky,new Color(.422f,.465f,.54f),.76f*(1-Night)*wet);
                haze=Color.Lerp(haze,new Color(.49f,.606f,.681f),.78f*(1-Night)*wet);
                blue=Color.Lerp(blue,haze,.43f*wet);
            }
            if(Indoors)
            {
                if(overcast>=0)
                {
                    earth=Color.Lerp(new Color(.189f,.121f,.071f),new Color(.067f,.036f,.025f),Night);
                    sky=Color.Lerp(new Color(.34f,.339f,.354f),new Color(.092f,.113f,.169f),Night);
                }
                else
                {
                    earth=new Color(.231f,.147f,.082f);
                    sky=new Color(.346f,.311f,.272f);
                    sun.intensity=.34f;
                }
            }
            RenderSettings.ambientLight=sky;
            Shader.SetGlobalColor("_BaySky",sky);
            Shader.SetGlobalColor("_BayGround",earth);
            Shader.SetGlobalColor("_BayHaze",haze);
            Shader.SetGlobalColor("_BayZenith",blue);
            Shader.SetGlobalVector("_BaySun",lightDir);
            Shader.SetGlobalVector("_BayClimate",new Vector4(Night,Indoors?1:season,wet,clock));
            float mist=Fog?(.49f+dusk*.35f+(hour<9?dusk*.4f:0)+wet*.84f+(season==3?.18f:0)):.084f;
            Shader.SetGlobalVector("_BayWeather",new Vector4(walker?9:Max(9,distance*.75f),mist,1+wet*.42f,dusk));
            adjust.postExposure.value=(Indoors?.43f:.16f)+.29f*Night;
            bloom.intensity.value=Indoors?.17f:.149f+Night*.22f;
            dof.active=Quality==2 && TiltShift>.04f && !Indoors && !walker && distance>9 && distance<63;
            dof.focusDistance.value=walker?6.2f:distance;
            dof.gaussianStart.value=walker?21:Max(13,distance*1.235f);
            dof.gaussianEnd.value=walker?60:Max(30,distance*1.76f);
            dof.gaussianMaxRadius.value=Clamp(TiltShift*(walker?.61f:.92f),.04f,1.32f);
            UpdateMirror();
        }

        void UpdateMirror()
        {
            float h=eye.transform.position.y;
            bool on=Quality>0 && reflection && !Indoors && h>.16f && h<(Quality==2?16.2f:8.5f);
            mirror.enabled=on;
            Shader.SetGlobalFloat("_MirrorEnabled",on?1:0);
            if(!on)return;
            Transform source=eye.transform;
            Vector3 position=source.position;
            position.y=-position.y;
            Vector3 forward=Vector3.Reflect(source.forward,Vector3.up);
            mirror.transform.SetPositionAndRotation(position,Quaternion.LookRotation(forward,Vector3.up));
            mirror.fieldOfView=eye.fieldOfView;
            mirror.aspect=eye.aspect;
            mirror.ResetProjectionMatrix();
            var m=mirror.worldToCameraMatrix;
            Vector3 normal=m.MultiplyVector(Vector3.up).normalized;
            Vector3 p=m.MultiplyPoint(new Vector3(0,.033f,0));
            Vector4 plane=new Vector4(normal.x,normal.y,normal.z,-Vector3.Dot(p,normal));
            mirror.projectionMatrix=mirror.CalculateObliqueMatrix(plane);
            Shader.SetGlobalMatrix("_BayReflectionVP",GL.GetGPUProjectionMatrix(mirror.projectionMatrix,true)*m);
        }

        public void Dispose()
        {
            ReleaseReflection();
            if(volume && volume.profile) {
                if(Application.isPlaying)Object.Destroy(volume.profile);
                else Object.DestroyImmediate(volume.profile);
            }
        }
    }
}
