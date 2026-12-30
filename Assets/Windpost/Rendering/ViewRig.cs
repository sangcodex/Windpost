using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed class ViewRig
    {
        public readonly Camera camera;
        readonly Transform eye;
        readonly World world;
        readonly Player hero;
        readonly Town town;
        Vector3 focus,follow,free;
        float zoom, yaw, tilt, radius=5.27f, reach=5.27f;
        float progress;
        public bool First;
        public bool Photo{get;private set;}
        public float Progress=>progress;
        public bool AtRest=>hero.Walking?progress>=.9999f:progress<.0001f;
        public float Distance=>Photo?12: Lerp(zoom,7,progress);
        public Vector2 Forward=>Vector2.down.Turn(Photo || hero.Walking?yaw:town.heading);

        public ViewRig(Camera main,World world,Player hero)
        {
            camera=main;
            eye=main.transform;
            this.world=world;
            this.hero=hero;
            town=world.town;
            focus=town.focus.Up(2.51f);
            zoom=town.zoom;
            Update(0);
        }

        static Vector3 Offset(float angle, float elevation)
        {
            float v=elevation*Deg2Rad;
            return (Vector2.up.Turn(angle)*Cos(v)).Up(Sin(v));
        }

        public void Orbit(Vector2 rel)
        {
            if(Photo || hero.Walking)
            {
                yaw+=rel.x*.182f;
                tilt=Clamp(tilt-rel.y*.175f,Photo || First || hero.Indoors?-84:-28,84);
            }
            else
            {
                town.heading=Repeat(town.heading+rel.x*.198f,360);
                town.elevation=Clamp(town.elevation-rel.y*.175f,9,83);
            }
        }

        public void Pan(Vector2 units)
        {
            if(units.sqrMagnitude==0)return;
            town.focus=Vector2.ClampMagnitude(town.focus+units.Turn(town.heading),36f);
        }

        public void Drift(Vector3 axis,float dt)
        {
            free+=eye.TransformDirection(axis)*dt*11;
            free.y=Clamp(free.y,.27f,96);
            free.x=Clamp(free.x,-71,71);
            free.z=Clamp(free.z,-71,71);
        }

        public void Zoom(float value)
        {
            if(Photo)camera.fieldOfView=Clamp(camera.fieldOfView*value,15,90);
            else if(hero.Walking)radius=Clamp(radius*value,2.21f,9.8f);
            else town.zoom=Clamp(town.zoom*value,8.2f,107);
        }

        public void SwitchView()
        {
            if(hero.Walking)
            {
                hero.Exit();
                town.focus=hero.Flat;
                town.heading=Repeat(yaw,360);
                town.elevation=Max(town.elevation,26);
            }
            else
            {
                Vector2 spawn=town.focus.magnitude<2f?town.spawn:town.focus;
                Visit(spawn,town.heading);
            }
        }

        public void Visit(Vector2 point,float direction)
        {
            yaw=direction;
            tilt=13;
            First=false;
            hero.Enter(point,direction+180);
            follow=hero.Position;
        }

        public void SetLook(float angle,float elevation)
        {
            yaw=angle;
            tilt=elevation;
            follow=hero.Position;
            reach=radius;
        }

        public void ToggleCamera()
        {
            if(hero.Indoors)return;
            Photo=!Photo;
            if(Photo)
            {
                free=eye.position;
                yaw=eye.eulerAngles.y-180;
                tilt=DeltaAngle(0,eye.eulerAngles.x);
                hero.person.root.gameObject.SetActive(true);
            }
        }

        public void Home()
        {
            town.focus=Vector2.zero;
            town.heading=-6;
            town.elevation=30;
            town.zoom=60.7f;
        }

        public void Update(float dt)
        {
            if(Photo)
            {
                eye.position=free;
                eye.rotation=Quaternion.Euler(tilt,180+yaw,0);
                return;
            }
            float damp=1-Exp(-dt*10f);
            zoom=Lerp(zoom,town.zoom,damp);
            float height=Clamp(world.field.Height(town.focus)+1.46f,1,9);
            focus=Vector3.Lerp(focus,town.focus.Up(height),damp);
            progress=MoveTowards(progress,hero.Walking?1:0,dt*.673f);
            float blend=SmoothStep(0,1,progress);
            Vector3 target=focus;
            Vector3 p=target+Offset(town.heading,town.elevation)*zoom;
            p.y=Max(p.y,world.field.Ground(p.Flat())+1.66f);
            float fov=35.5f;
            if(progress>0)
            {
                follow=Vector3.Lerp(follow,hero.Position,1-Exp(-dt*18f));
                if(Vector3.Distance(follow,hero.Position)>15)follow=hero.Position;
                bool fp=First || hero.Indoors;
                Vector3 center=follow+Vector3.up*((fp?1.365f:1.06f)-(hero.Seated?.117f:0));
                float attention=fp?0:hero.Pat;
                Vector3 cat=hero.PetPoint-hero.Position;
                float angle=Atan2(cat.x,cat.z)*Rad2Deg;
                float side=DeltaAngle(yaw,angle)>=0?1:-1;
                var gaze=(hero.Position+hero.PetPoint)*.5f+Vector3.up*.652f;
                center=Vector3.Lerp(center,gaze,attention);
                Vector3 back=Offset(LerpAngle(yaw,angle-side*83,attention),Lerp(tilt,21,attention));
                float distance=Lerp(radius,2.67f,attention);
                if(!fp && Physics.SphereCast(center,.159f,back,out var block,radius,~((1<<8)|(1<<4)),QueryTriggerInteraction.Ignore))
                    distance=Max(.02f,block.distance-.08f);
                reach=Min(distance,reach+dt*8.5f);
                if(hero.Walking)
                {
                    bool show=!fp && reach>.79f;
                    if(hero.person.root.gameObject.activeSelf!=show)hero.person.root.gameObject.SetActive(show);
                }
                var tail=fp?center+Vector3.up*.049f:center+back*reach;
                p=Vector3.Lerp(p,tail,blend)+Vector3.up*(Sin(blend*PI)*4.8f);
                target=Vector3.Lerp(target,fp || reach<.15f?tail-back:center,blend);
                fov=Lerp(fov,fp?66:56,blend);
            }
            camera.fieldOfView=fov;
            eye.position=p;
            if((target-p).sqrMagnitude>.0001f)eye.rotation=Quaternion.LookRotation(target-p);
        }

        public Vector2 WorldPoint(Vector2 pixel,out int id)
        {
            var ray=camera.ScreenPointToRay(pixel);
            id=0;
            if(Physics.Raycast(ray,out var hit,220,~(1<<8),QueryTriggerInteraction.Ignore))
            {
                if(hit.collider.TryGetComponent<LotId>(out var item)) id=item.number;
                else if(hit.point.y>=0)return hit.point.Flat();
            }
            float plane=1;
            Vector3 p=ray.origin;
            if(ray.direction.y>=-.02f)return new Vector2(86,86);
            for(int i=0;i<6;i++)
            {
                p=ray.GetPoint((plane-ray.origin.y)/ray.direction.y);
                plane=Max(0,world.field.Height(p.Flat()));
            }
            return p.Flat();
        }
    }
}
