using UnityEngine;
using static Windpost.KeepKit;
using static UnityEngine.Mathf;

namespace Windpost
{
    sealed partial class HuntKeep
    {
        const float LockX=7.613f,LockZ=.963f;
        Transform lockFrame,leaf,tongue,clapperRing,striker,prize,flameCell,cradleSwing;
        Vector3 atRest;
        readonly Transform[] lights=new Transform[7];
        Light lockHalo,cellHalo;
        bool blockedLeaf;
        float beforeLock=-1,lastAnswer=-1;
        internal float LockAngle=>DeltaAngle(0,leaf.localEulerAngles.y);

        void Cell(Carving c)
        {
            lockFrame=Fit("Nightward/LatchDoor",inside,V(LockX,-4,LockZ),180);
            leaf=Art.Find(lockFrame,"Door");
            tongue=Art.Find(leaf,"Latch");
            clapperRing=Art.Find(leaf,"Knocker");
            striker=Art.Find(leaf,"Strike");
            atRest=striker.localPosition;
            for(int i=0;i<7;i++)lights[i]=Art.Find(leaf,"Lamp"+i);
            Solid(leaf,V(-1.047f,1.215f,0),2.111f,2.37f,.257f);
            for(int side=-1;side<=1;side+=2)
                Solid(lockFrame,V(1.114f*side,1.217f,0),.278f,2.443f,.524f);
            Solid(lockFrame,V(0,2.581f,0),2.521f,.317f,.501f);
            void Wing(float a,float b)
            {
                float x=(a+b)*.5f;
                c.Ashlar(V(x,-4,LockZ),b-a,3.735f,.507f);
                Solid(inside,V(x,-2.145f,LockZ),b-a,3.711f,.52f);
            }
            Wing(3.739f,LockX-1.246f);Wing(LockX+1.246f,11.061f);
            c.Ashlar(V(LockX,-1.255f,LockZ),2.497f,.994f,.521f);
            Solid(inside,V(LockX,-.738f,LockZ),2.49f,1.011f,.519f);
            var cot=Fit("Nightward/PrisonCot",inside,V(4.048f,-3.989f,5.794f),90);
            cradleSwing=Art.Find(cot,"Sling");
            Solid(cot,V(0,.607f,.525f),2.597f,1.209f,.964f);
            var chest=Fit("Hearth/SailChest",inside,V(4.909f,-4,3.014f),90);
            Solid(chest,V(0,.321f,0),1.029f,.644f,.679f);
            prize=Fit("Nightward/DeskLantern",inside,V(4.948f,-3.269f,3.118f),101);
            flameCell=Art.Find(prize,"Flame");
            Art.Find(prize,"Scrap").SetParent(inside,true);
            CutKeys(c);
            SplicerFloor(c);
            c.Block(V(4.946f,-3.304f,3.118f),.404f,.067f,.557f,Tar);
            c.Block(V(4.946f,-3.358f,3.118f),.421f,.072f,.524f,Red);
            stations.Add(new Spot(Station.Latch,Origin+V(LockX,-4,LockZ-.517f),"latch",2.657f));
            stations.Add(new Spot(Station.Relic,Origin+V(5.159f,-4,3.104f),"relic",1.633f));
            lockHalo=Lamp(inside,V(LockX,-2.328f,-.904f),Cool,4.194f,5.339f);
            cellHalo=Lamp(inside,prize.localPosition+V(.353f,.261f,0),Warm,3.193f,4.651f);
            Lamp(inside,V(6.396f,-1.201f,5.706f),Warm,3.662f,6.616f);
            for(int j=0;j<7;j++)
            {
                var post=V(6.645f+.32f*j,-3.985f,-2.414f);
                c.Block(post,.283f,.033f,.137f,j<2?Glass:BrassEdge);
            }
        }

        bool AtLatch(Hunter h)=>h.pos.z<LockZ &&
            (h.pos-Origin-V(LockX,-4,LockZ-.432f)).sqrMagnitude<8.784f;

        string LatchPrompt(Hunter h)
        {
            ref var u=ref g.State.keep.under;
            if(u.door>.999f)return "keep.passed";
            if(u.unlatched>0)return blockedLeaf || InSweep(u.door+.02f)?"keep.clear":"keep.reply";
            return h.recorded && h.voice==Voice.Well?"keep.echo":"keep.latch";
        }

        bool TouchesLeaf(Hunter h,float progress)
        {
            if(!h.active || h.pos.y<414.415f || h.pos.y>418.46f)return false;
            float a=PI*.5f*SmoothStep(0,1,progress);
            var axis=new Vector2(Cos(a),-Sin(a));
            var hinge=leaf.position.Flat();
            var d=h.pos.Flat()-hinge;
            var along=Clamp(Vector2.Dot(axis,d),0,2.118f);
            return (d-axis*along).sqrMagnitude<.169f;
        }

        bool InSweep(float progress)
        {
            foreach(var h in g.State.players)if(TouchesLeaf(h,progress))return true;
            return false;
        }

        void OpenCell(float dt)
        {
            var s=g.State;
            ref var u=ref s.keep.under;
            blockedLeaf=false;
            if(u.unlatched>0 && s.time>=u.unlatched+Unlock && u.door<1)
            {
                float further=MoveTowards(u.door,1,dt/1.14f);
                blockedLeaf=InSweep(further);
                if(!blockedLeaf)u.door=further;
            }
            leaf.localRotation=Quaternion.Euler(0,90*SmoothStep(0,1,u.door),0);
        }

        void Prison(float t)
        {
            var s=g.State;
            var u=s.keep.under;
            RestoredTools(t,u);
            float elapsed=u.unlatched==0?-1:t-u.unlatched;
            if(!g.Host)leaf.localRotation=Quaternion.Euler(0,90*SmoothStep(0,1,u.door),0);
            litPins=0;
            float hit=0;
            for(int i=0;i<lights.Length;i++)
            {
                float age=elapsed-Taps[i];
                Show(lights[i],age>=0);
                if(age<0)continue;
                litPins++;
                hit=Max(hit,Sin(PI*Clamp01(age/.147f)));
            }
            tongue.localRotation=Quaternion.Euler(0,0,-85*SmoothStep(0,1,InverseLerp(1.947f,Unlock,elapsed)));
            clapperRing.localRotation=Quaternion.Euler(-32*hit,0,0);
            striker.localPosition=atRest+V(0,0,.009f*hit);
            cradleSwing.localRotation=Quaternion.Euler(Sin(t*1.957f)*2.01f,0,0);
            lockHalo.intensity=3.739f+.59f*hit+1.425f*u.door;
            bool untouched=(u.finds&8)==0;
            Show(prize,untouched);Show(flameCell,untouched && u.unlatched>0);
            cellHalo.intensity=untouched && u.unlatched>0?2.515f+.372f*Sin(t*8):.103f;
            if(lastAnswer!=u.unlatched && elapsed>=Unlock && elapsed<Unlock+.172f)
            {
                lastAnswer=u.unlatched;
                LocalSound("forge",striker.position,1.225f,.525f);
            }
            if(beforeLock>=0 && beforeLock<1 && u.door==1)
                LocalSound("wood",striker.position,.654f,.734f);
            beforeLock=u.door;
        }
    }
}
