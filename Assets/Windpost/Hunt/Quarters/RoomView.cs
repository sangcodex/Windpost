using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        bool furnishing;
        int carried=-1,pointed=-1,basisRevision;
        Transform display;
        Renderer[] homeSurfaces,displaySurfaces;
        MaterialPropertyBlock previewColor;
        Setting trialDrop;
        float pickupTime;
        string objection;
        internal bool Decorating=>furnishing;
        internal string CannotPlace=>objection;
        internal int Carried=>carried;

        bool RoomKeys()
        {
            if(furnishing)
            {
                if(Press(Key.B))FinishDecorating();
                else if(Press(Key.F5) && Host)Save(true);
                return true;
            }
            if(paused || inventory || Building || surveying || !HuntKeep.InRoom(Me) || !Press(Key.B))return false;
            if(watching){watching=false;yaw=watchYaw;pitch=watchPitch;}
            furnishing=true;
            toastTime=0;
            pointed=-1;
            pickupTime=State.time;
            SetMouse();
            Sound("wood",1.06f);
            return true;
        }

        void FinishDecorating()
        {
            PutBack();
            furnishing=false;
            Eye.orthographic=false;
            guardClick=.18f;
            SetMouse();
        }

        void PutBack()
        {
            if(carried<0)return;
            foreach(var skin in homeSurfaces)if(skin)skin.forceRenderingOff=false;
            Art.Remove(display);
            homeSurfaces=displaySurfaces=null;
            display=null;
            carried=-1;
            objection=null;
        }

        void CarryPiece(int slot)
        {
            PutBack();
            var model=keep.PieceAt(slot);
            var plan=State.keep.chamber;
            carried=slot;
            basisRevision=plan.revision;
            trialDrop=plan.Get(slot);
            display=Object.Instantiate(model,model.parent,false);
            foreach(var owner in display.GetComponentsInChildren<MeshOwner>(true))owner.target=null;
            foreach(var box in display.GetComponentsInChildren<Collider>(true))box.enabled=false;
            foreach(var lamp in display.GetComponentsInChildren<Light>(true))lamp.enabled=false;
            homeSurfaces=model.GetComponentsInChildren<Renderer>(true);
            foreach(var skin in homeSurfaces)skin.forceRenderingOff=true;
            previewColor??=new MaterialPropertyBlock();
            displaySurfaces=display.GetComponentsInChildren<Renderer>(true);
            Sound("wood",1.17f,.44f);
        }

        void FollowPiece(Vector2 pointer)
        {
            var mouse=Mouse.current;
            float wheel=mouse!=null?mouse.scroll.ReadValue().y:0;
            int turn=Press(Key.R)?90:Press(Key.Q) || wheel<0?-15:Press(Key.E) || wheel>0?15:0;
            int increment=Down(Key.Space)?1:10;
            trialDrop=new Setting(RoundToInt(pointer.x*100/increment)*increment,
                RoundToInt(pointer.y*100/increment)*increment,(trialDrop.yaw+turn+360)%360);
            display.SetPositionAndRotation(trialDrop.Center.Up(424),Quaternion.Euler(0,trialDrop.yaw,0));
            objection=keep.Objection(carried,trialDrop);
            previewColor.SetVector("_Ghost",objection==null?new Vector4(.14f,1,.74f,.49f):
                objection=="room.same"?new Vector4(.89f,.65f,.35f,.55f):new Vector4(1,.075f,.029f,.78f));
            foreach(var r in displaySurfaces)r.SetPropertyBlock(previewColor);
        }

        int ObjectUnder(Vector2 p)
        {
            var plan=State.keep.chamber;
            int target=-1;
            float least=.093f;
            for(int i=0;i<RoomPlan.Count;i++)
            {
                float gap=Footprint.BoxDistance(plan.Get(i).Local(p),RoomPlan.Pieces[i].half);
                if(gap>=least)continue;
                least=gap;
                target=i;
            }
            return target;
        }

        HuntInput RoomCommand()
        {
            var plan=State.keep.chamber;
            if(!HuntKeep.InRoom(Me)){FinishDecorating();return default;}
            if(carried>=0 && basisRevision!=plan.revision)
            {
                PutBack();Toast(T("room.updated"));return default;
            }
            if(State.time-pickupTime<.088f || !Eye.orthographic)return default;
            var mouse=Mouse.current;
            if(mouse==null)return default;
            if(mouse.rightButton.wasPressedThisFrame)
            {
                if(carried>=0)PutBack();
                else FinishDecorating();
                return default;
            }
            if(Press(Key.Z))
            {
                if(carried>=0){PutBack();return default;}
                return new HuntInput{room=new RoomMove{command=2,revision=plan.revision}};
            }
            var ray=Eye.ScreenPointToRay(mouse.position.ReadValue());
            Vector2 p=ray.origin.Flat();
            pointed=ObjectUnder(p);
            bool choose=mouse.leftButton.wasPressedThisFrame;
            if(carried<0)
            {
                if(choose && pointed>=0)CarryPiece(pointed);
                for(int i=0;i<RoomPlan.Count;i++)
                    if(Press(i==9?Key.Digit0:(Key)((int)Key.Digit1+i)))CarryPiece(i);
                if(carried>=0)FollowPiece(p);
                return default;
            }
            FollowPiece(p);
            if(!choose && !Press(Key.Enter))return default;
            if(objection!=null)
            {
                if(objection=="room.same")PutBack();
                else Sound("wood",.43f,.51f);
                return default;
            }
            var order=new RoomMove{command=1,revision=basisRevision,slot=carried,where=trialDrop};
            PutBack();
            return new HuntInput{room=order};
        }

        void RoomCamera()
        {
            Cutaway(false);
            Eye.orthographic=true;
            Eye.orthographicSize=Max(4.29f,7.474f/Eye.aspect);
            Eye.transform.SetPositionAndRotation(new Vector3(8.165f,427.731f,2.443f),Quaternion.Euler(90,-90,0));
        }
    }
}
