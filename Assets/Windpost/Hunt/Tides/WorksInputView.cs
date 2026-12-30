using UnityEngine;
using UnityEngine.InputSystem;
using static UnityEngine.Mathf;

namespace Windpost
{
    public sealed partial class HuntTides
    {
        public bool Housing=>(int)guide.type>=(int)Works.Shelter;
        WharfArt preview;
        readonly Wharf guide=new Wharf();
        Vector2 pointer, corner;
        bool selecting, sampled;
        int moving;
        string warning;
        static readonly Color SeaInk=new Color(.64f,.96f,.90f), Chalk=new Color(1,.89f,.63f);

        bool printing,dragging,transplant;
        int planBasis;
        float angleHold,removeUntil;
        int removing;
        Vector2 lastBuilt;
        float railPlane;
        int railHeading;
        bool placed;
        Vector2 placedPixel;
        static bool Keyed(Key key)=>Keyboard.current[key].wasPressedThisFrame;

        internal void CloseBuilding()
        {
            Building=selecting=sampled=printing=dragging=isolated=help=placed=transplant=false;
            moving=removing=0;
            Pan=Vector2.zero;
            request=default;readUntil=0;overwrite=-1;album=false;
        }

        internal bool CancelPlan()
        {
            if(!Building)return false;
            if(help)help=false;
            else if(album)album=false;
            else if(moving!=0 || selecting || printing || removing!=0)ClearModes();
            else CloseBuilding();
            return true;
        }

        void ClearModes()
        {
            moving=removing=0;
            selecting=printing=dragging=transplant=placed=false;
        }

        internal void Pick(int id)
        {
            if((uint)id>=Wharf.KitSize)return;
            ClearModes();
            guide.type=(Works)id;
            guide.lift=guide.datum=0;
            if(!guide.CanRise)guide.tier=0;
            manual=false;
            sampled=false;
        }

        internal void Deck(int delta)
        {
            if(guide.CanRise)guide.tier=Clamp(guide.tier+delta,0,Wharf.Stories-1);
            else guide.lift=Clamp(guide.lift+delta,-2,3);
        }

        internal void Toggle(int action)
        {
            switch(action)
            {
                case 0:help=!help;album=false;break;
                case 1:free=!free;break;
                case 2:isolated=!isolated;break;
                case 3:Deck(-1);break;
                case 4:Deck(1);break;
                case 5:ClearModes();Pan=Vector2.zero;break;
                case 6:PrintMode();break;
                case 7:CloseBuilding();break;
                case 8:album=!album;help=false;overwrite=-1;break;
            }
        }

        void PrintMode(bool move=false)
        {
            if(State.pattern.Count==0){game.Advise("works.select");return;}
            if(move && MasterCopy){game.Advise("album.template");return;}
            bool active=!printing || move!=transplant;
            ClearModes();
            album=false;
            printing=active;
            planBasis=State.drawing;
            transplant=move;
            requestedYaw=guide.yaw=0;
        }

        void Stow(Wharf w)
        {
            if(moving!=0 || w==null){moving=0;return;}
            ClearModes();
            moving=w.id;
            guide.type=w.type;requestedYaw=guide.yaw=w.yaw;
            guide.dye=w.dye;guide.lift=w.lift;guide.tier=w.tier;guide.datum=w.datum;
            manual=true;
        }

        internal void PanCamera(Vector2 delta)
        {
            if(!Building || help)return;
            Pan=Vector2.ClampMagnitude(Pan+delta,23);
        }

        void Orient(bool shift,float dt)
        {
            if(Keyed(Key.R))
            {
                requestedYaw=guide.yaw=(guide.yaw+(shift?15:90))%360;
                manual=true;
            }
            if(Keyed(Key.C))guide.dye=(guide.dye+1)%4;
            if(Keyed(Key.Space))free=!free;
            if(Keyed(Key.V))isolated=!isolated;
            if(Keyed(Key.Home))Pan=Vector2.zero;
            if(Keyed(Key.LeftBracket))guide.lift=Max(-2,guide.lift-1);
            if(Keyed(Key.RightBracket))guide.lift=Min(3,guide.lift+1);
            if(Keyed(Key.PageUp) || Keyed(Key.Period))Deck(1);
            if(Keyed(Key.PageDown) || Keyed(Key.Comma))Deck(-1);
            int dir=(Keyboard.current.eKey.isPressed?1:0)-(Keyboard.current.qKey.isPressed?1:0);
            if(dir==0){angleHold=0;return;}
            float interval=angleHold;
            angleHold+=dt;
            int Turn(float t)=>t<=0?0:1+FloorToInt(Max(0,t-.18f)*71);
            int step=Turn(angleHold)-Turn(interval);
            if(step==0)return;
            if(!manual)requestedYaw=guide.yaw;
            manual=true;
            requestedYaw=guide.yaw=(requestedYaw+360+step*dir)%360;
        }

        static Works Variant(Works w)
        {
            if(w==Works.OakFloor)return Works.StoneFloor;
            if(w==Works.StoneFloor)return Works.OakFloor;
            if(w>=Works.OakPanel && w<=Works.OakDoor)return w+3;
            if(w>=Works.StonePanel && w<=Works.StoneDoor)return w-3;
            return w;
        }

        WorksInput RequestLever(bool shift)
        {
            var w=ById(picked);
            if(w==null || !w.Hinged)w=Mechanism(pointer,1.35f);
            var cmd=new WorksInput{command=3,target=w?.id??0,at=w?.at??pointer};
            if(w!=null && w.Sluice)
            {
                cmd.command=17;cmd.basis=w.Setting;
                cmd.kind=shift?(w.Setting+1)%4:w.open?0:3;
            }
            return cmd;
        }

        public void Read(ref HuntInput input,float dt)
        {
            if(Naming){EditName(ref input);return;}
            var kb=Keyboard.current;
            var mouse=Mouse.current;
            if(kb==null || mouse==null)return;
            var h=game.State.players[game.Local];
            if(Keyed(Key.B))
            {
                if(Building){CloseBuilding();input=default;return;}
                if(!Roadstead.Mainland(h.pos.Flat())){game.Advise("roads.public");return;}
                if(!h.AtRest && h.pos.y<64 && h.hp>0)Building=true;
            }
            if(h.pos.y>=64 || h.hp<=0 || h.AtRest || !Roadstead.Mainland(h.pos.Flat()))CloseBuilding();
            if(!Building)return;
            input=new HuntInput{yaw=input.yaw};
            bool shift=kb.leftShiftKey.isPressed || kb.rightShiftKey.isPressed;
            if(h.boat)
            {
                Probe(mouse.position.ReadValue(),true);
                if(sampled && (Keyed(Key.G) || mouse.leftButton.wasPressedThisFrame))input.works=RequestLever(shift);
                return;
            }
            OpenDrawing(h);
            if(Keyed(Key.O))Toggle(8);
            if(Keyed(Key.Slash))Toggle(0);
            if(Keyed(Key.Tab))Pick(((PageIndex+(shift?Wharf.Pages-1:1))%Wharf.Pages)*8);
            for(int j=0;j<8;j++)if(Keyed((Key)((int)Key.Digit1+j)))Pick(j+PageIndex*8);
            if(printing && planBasis!=State.drawing)
            {
                ClearModes();
                game.Advise("works.changed");
                return;
            }
            if(Keyed(Key.P))PrintMode(shift);
            if(removing>0 && Time.time>removeUntil)removing=0;
            if(Keyed(Key.Z)){ClearModes();input.works.command=4;return;}
            Orient(shift,dt);
            var cursor=mouse.position.ReadValue();
            if(game.BenchPointer(cursor,mouse.leftButton.wasPressedThisFrame) || help)
            {
                sampled=dragging=placed=false;
                if(request.command!=0){input.works=request;request=default;}
                return;
            }
            if(!mouse.leftButton.isPressed)dragging=false;
            if((cursor-placedPixel).sqrMagnitude>36 || Keyed(Key.R) || Keyed(Key.E) || Keyed(Key.Q) ||
                Keyed(Key.LeftBracket) || Keyed(Key.RightBracket) || Keyed(Key.C) ||
                Keyed(Key.V) || Keyed(Key.PageDown) || Keyed(Key.PageUp) || Keyed(Key.Comma) || Keyed(Key.Period))placed=false;
            bool exact=shift || free;
            Probe(cursor,exact);
            if(!sampled)return;
            var cmd=new WorksInput{kind=(int)guide.type,at=guide.at,lift=guide.lift,dye=guide.dye,yaw=guide.yaw,
                tier=guide.tier,datum=Max(0,guide.datum),onDeck=guide.onDeck,basis=State.drawing};
            if(Keyed(Key.N)){BeginName(pointer);return;}
            if(Keyed(Key.F)){cmd.command=10;cmd.at=pointer;}
            else if(Keyed(Key.T)){cmd.command=5;cmd.at=pointer;}
            else if(Keyed(Key.G))cmd=RequestLever(shift);
            else if(Keyed(Key.X)){Stow(ById(picked)??Nearest(pointer,.52f));return;}
            else if(Keyed(Key.J) || Keyed(Key.H))
            {
                var w=ById(picked)??Nearest(pointer,.43f);
                if(w==null){game.Advise("works.empty");return;}
                cmd.command=Keyed(Key.H)?13:12;
                cmd.at=w.at;cmd.target=w.id;
                cmd.kind=(int)(shift?Variant(w.type):w.type);
                if(shift)cmd.dye=w.dye;
            }
            else if(Keyed(Key.L))
            {
                if(!selecting)
                {
                    ClearModes();
                    corner=exact?pointer:RoundPoint(pointer,1);
                    selecting=true;
                    return;
                }
                cmd.command=7;cmd.corner=corner;selecting=false;
            }
            else if(Keyed(Key.Backspace) && State.pattern.Count>0)
            {
                if(MasterCopy){game.Advise("album.template");return;}
                if(removing==0 || removing!=State.drawing)
                {
                    removing=State.drawing;removeUntil=Time.time+2.4f;
                    game.Advise("works.confirmBatch");
                    return;
                }
                cmd.command=14;
                cmd.at=h.pos.Flat();
                ClearModes();
            }
            else if(Keyed(Key.Y) || Keyed(Key.K) || printing && mouse.leftButton.wasPressedThisFrame)
            {
                if((Keyed(Key.K) || printing && transplant) && MasterCopy){game.Advise("album.template");return;}
                bool move=Keyed(Key.K) || !Keyed(Key.Y) && printing && transplant;
                if(State.pattern.Count>0 && !MasterCopy && game.State.guestKnown && State.designer!=game.Local+1 &&
                    (!printing || transplant!=move))
                {
                    PrintMode(move);
                    game.Advise("dockfix.review");
                    return;
                }
                cmd.command=move?11:8;
                if(printing)cmd.yaw=requestedYaw;
                if(cmd.command==11)ClearModes();
            }
            else if(mouse.rightButton.wasPressedThisFrame)
            {
                if(moving>0 || selecting || printing || removing>0){ClearModes();return;}
                var w=ById(picked)??Nearest(pointer,.49f);
                cmd.command=2;cmd.at=w?.at??pointer;cmd.target=w?.id??0;
            }
            else if(!selecting && (mouse.leftButton.wasPressedThisFrame ||
                (mouse.leftButton.isPressed && dragging && moving==0 && guide.Joint &&
                 (guide.at-lastBuilt).sqrMagnitude>11.98f && Check(game.Local,guide)==null)))
            {
                cmd.command=moving>0?6:1;
                cmd.target=moving;
                if(moving>0 && Check(game.Local,guide,moving)!=null){game.Advise(Check(game.Local,guide,moving));return;}
                if(!dragging)
                {
                    railHeading=guide.yaw;
                    railPlane=guide.Modular?guide.Elevation:Max(Terrain.Ground(guide.at),Level(guide.at));
                }
                placed=Check(game.Local,guide,moving)==null;
                placedPixel=cursor;
                dragging=placed && guide.Joint && moving==0;
                moving=0;
                lastBuilt=guide.at;
            }
            input.works=cmd;
        }

        public void Draw()
        {
            var here=game.State.players[game.Local];
            if(!Naming && !Album)game.StormPanel();
            if(here.pos.y>=64 || Naming)return;
            DrawSchools();
            foreach(var w in State.works)
            {
                if(!w.Sluice || !Building && (w.at-here.pos.Flat()).sqrMagnitude>49)continue;
                game.Label(w.at.Up(w.Crest+2.9f),Abs(w.Goal-w.aperture)<.003f?
                    game.T("works.gate",RoundToInt(100*w.aperture)):
                    game.T("locks.motion",RoundToInt(100*w.aperture),RoundToInt(100*w.Goal)),Chalk);
            }
            if(!Building)return;
            foreach(int k in grid.pools)
            {
                var at=TideGrid.At(k);
                var named=Named(grid.Basin(at));
                game.Label(at.Up(grid.level[k]+.9f),game.T("works.level",
                    Title(named),grid.level[k],Ocean),SeaInk);
            }
            if(selecting)game.Label(corner.Up(1.3f),game.T("works.corner"),Chalk);
        }
    }
}
