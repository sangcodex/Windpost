using UnityEngine;
using UnityEngine.InputSystem;

namespace Windpost
{
    public sealed partial class HuntGame
    {
        GearOrder pendingOrder;
        bool useStore;
        int packTab,packSlot,packMark,packPin,packStyle;
        internal bool PackVisible=>inventory;

        void PackKeys()
        {
            if(FittingKeys())return;
            var pad=Gamepad.current;
            bool prev=pad?.leftShoulder.wasPressedThisFrame==true;
            if(Press(Key.Tab) || prev || pad?.rightShoulder.wasPressedThisFrame==true)
            {
                packTab=(packTab+(prev || Down(Key.LeftShift)?5:1))%6;
                if(packTab==1)packMark=(int)Me.gear.marks[packSlot];
                Sound("paper");
            }
            int count=packTab==3?StarfallWardrobe.Count:6;
            for(int i=0;i<count;i++)
            {
                var key=i switch {
                    StarfallWardrobe.Drift=>Key.Minus,
                    StarfallWardrobe.Strand=>Key.Equals,
                    9=>Key.Digit0,
                    _=>(Key)((int)Key.Digit1+i)
                };
                if(!Press(key))continue;
                if(packTab==0)packSlot=i;
                else if(packTab==1)packMark=i;
                else if(packTab==2 && i<4)packPin=i;
                else if(packTab==3)packStyle=i;
                else if(packTab==5)leaf=i;
                else if(packTab==4 && Station(Me)==GearPlace.Store && i>=2)
                    Submit((GearAction)((int)GearAction.StoreFish+i-2));
                else if(packTab==4 && i<4)Submit((GearAction)((int)GearAction.Deposit+i));
            }
            if(Press(Key.H) && Station(Me)==GearPlace.Smith)useStore=!useStore;
            if(Press(Key.U) && packTab==0)Submit(GearAction.Temper);
            else if(Press(Key.R) && packTab==0)Submit(GearAction.Repair);
            else if(Press(Key.Enter) || pad?.buttonSouth.wasPressedThisFrame==true)
            {
                if(packTab==0)Submit(GearAction.Wear);
                else if(packTab==1)Submit(GearAction.Engrave,packMark);
                else if(packTab==2)Submit(GearAction.Pin,packPin);
                else if(packTab==3)Submit(GearAction.Clothes,packStyle);
                else if(packTab==4 && pad?.buttonSouth.wasPressedThisFrame==true)
                {
                    supplyFocus=Mathf.Min(supplyFocus,SupplyCount-1);
                    if(supplyFocus>=2 && Station(Me)==GearPlace.Store)
                        Submit((GearAction)((int)GearAction.StoreFish+supplyFocus-2));
                    else Submit((GearAction)((int)GearAction.Deposit+supplyFocus));
                }
            }
        }

        GearOrder Request(GearAction action,int item)=>new GearOrder{
            action=action,slot=packSlot,item=item,revision=Me.gear.revision,shared=useStore
        };

        void Submit(GearAction action,int item=0)
        {
            var order=Request(action,item);
            var why=GearRules.Check(State,Local,order,Station(Me));
            if(why!=null)Toast(T(why));
            else pendingOrder=order;
        }

        internal void OpenPack(bool forge)
        {
            inventory=true;
            ResetFitting();
            packSlot=Me.weapon;
            packMark=(int)Me.gear.marks[packSlot];
            packPin=(int)Me.gear.pin;
            packStyle=Me.appearance;
            packTab=forge?0:Station(Me) switch
            {
                GearPlace.Kitchen or GearPlace.Store or GearPlace.Market=>4,
                GearPlace.Wardrobe=>3,_=>0
            };
            useStore=false;
            guardClick=.16f;
            SetMouse();
        }

        void Operate(int seat,GearOrder order)
        {
            if(!Host)return;
            var h=State.players[seat];
            bool ok=GearRules.Apply(State,seat,order,Station(h),out var status);
            Notify(seat,status);
            if(!ok)return;
            if(order.action==GearAction.Temper || order.action==GearAction.Repair || order.action==GearAction.Engrave)
            {
                h.Act(Chore.Hammer);
                h.yaw=h.pos.y>405?HuntKeep.WorkAngle(h.pos):
                    Tides.Home(h) is Wharf fixture?fixture.yaw+180:180;
            }
            else
            {
                h.Act(order.action==GearAction.Cook?Chore.Bowl:Chore.Change);
                if(seat==Local)Sound(order.action==GearAction.Cook?"drop":"paper");
            }
            saveClock=config.savePeriod-.73f;
        }

        void OrderButton(float x,float y,float w,GearAction action,string label,int item=0)
        {
            var order=Request(action,item);
            var why=GearRules.Check(State,Local,order,Station(Me));
            int price=GearRules.Price(Me.gear,order);
            string caption=price==0?T(label):T("gear.cost",T(label),price);
            if(packTab==4)
            {
                int id=action>=GearAction.StoreFish?(int)action-(int)GearAction.StoreFish+2:(int)action-(int)GearAction.Deposit;
                if(id==supplyFocus)Bar(x-6,y,4,45,Gold);
            }
            if(why==null)
            {
                if(Button(caption,x,y,w,45,true))Submit(action,item);
                return;
            }
            Bar(x,y,w,45,Teal,7);
            Text(caption,x+4,y,w-8,45,17,Paper,true);
            Text(T(why),x-3,y+48,w+6,25,15,Gold,true);
        }

        void Bag()
        {
            FittingCaption();
            if(PackCentered)return;
            float x=64,y=(height-561)*.5f;
            var station=Station(Me);
            Bar(x-33,y-24,912,610,Dark,4);
            Bar(x-32,y-24,910,2,Gold);
            Bar(x-32,y+583,910,1,Gold);
            Sigil(x+24,y+28,52,Gold);
            string label=station==GearPlace.Smith?"gear.smith":station==GearPlace.Kitchen?"gear.kitchen":"gear.title";
            Text(T(label),x+65,y,251,52,36,Paper,false,true);
            Text(T("gear.carry",Me.ore,State.oreBank,Me.fish,Me.supplies),x+314,y+8,524,42,19,Green,true);
            for(int i=0;i<6;i++)
            {
                if(!Button(T("gear.tab."+i),x+i*143,y+74,131,44,packTab==i))continue;
                packTab=i;
                if(i==1)packMark=(int)Me.gear.marks[packSlot];
            }
            if(packTab==4)FoodPanel(x,y+157);
            else if(packTab==5)Notes(x,y+143);
            else if(packTab==3)FittingRoom(x,y+148);
            else
            {
                int count=packTab==2?4:6;
                for(int row=0;row<count;row++)
                {
                    int i=packTab==0?rackOrder[row]:row;
                    int selected;
                    string caption;
                    switch(packTab)
                    {
                        case 1:
                            selected=packMark;
                            string source=Me.gear.Own((Engraving)i)?"gear.mold":
                                GearRules.Found(State,Me,(Engraving)i)?"gear.found":"gear.find";
                            caption=T("gear.rune."+i)+"     /     "+T(source);
                            break;
                        case 2:
                            selected=packPin;
                            caption=T("gear.pin."+i)+"     /     "+T(Me.gear.Own((Brooch)i)?"gear.own":"gear.found");
                            break;
                        default:
                            selected=packSlot;
                            string prefix=i==Me.weapon?T("gear.now"):(i+1).ToString();
                            caption=T("portrait.rack",prefix,T(HuntMoves.Labels[i]),
                                T("gear.rune."+(int)Me.gear.marks[i]),Me.gear.edge[i]);
                            break;
                    }
                    if(PackChoice(i,x,y+148+row*52,339,caption,selected))FocusPackItem(i);
                }
                Bar(x+362,y+148,1,305,Gold);
                GearDetail(x+388,y+145);
            }
            Bar(x,y+477,846,1,Gold);
            if(station==GearPlace.Smith)
            {
                if(Button(T(useStore?"gear.sharedOn":"gear.sharedOff"),x,y+507,311,45,useStore))useStore=!useStore;
            }
            else Text(T("gear.player",T("role."+Me.role),T("outfit."+Me.appearance)),x,y+501,340,52,19,Gold);
            Text(T(UsingPad?"portrait.padPack":packTab==5?"log.keys":packTab==3?"starfall.keys":packTab==4?station==GearPlace.Store?"home.storageKeys":"gear.foodKeys":"gear.keys"),x+320,y+506,340,45,16,Paper,true);
            if(Button(T(UsingPad?"portrait.padBack":"gear.intro"),x+671,y+507,175,45))ClosePack();
        }

        void FittingRoom(float x,float y)
        {
            int rows=(StarfallWardrobe.Count+1)/2;
            for(int i=0;i<StarfallWardrobe.Count;i++)
            {
                int row=i%rows;
                float at=x+(i/rows)*188,top=y+row*52;
                string key=i==StarfallWardrobe.Drift?"-":i==StarfallWardrobe.Strand?"=":((i+1)%10).ToString();
                string name=T("outfit."+i);
                if(PackChoice(i,at,top,180,key+"   "+name,packStyle,Headshot(i)))packStyle=i;
                if(Me.appearance==i)Bar(at+4,top+40,172,3,Green);
                if(!State.wardrobe.Owns(i))
                {
                    Bar(at+3,top+22,39,20,Teal);
                    Text(T("portrait.look"),at+3,top+22,39,20,14,Gold,true);
                }
            }
            x+=400;
            var look=StarfallWardrobe.Look(packStyle);
            bool named=packStyle>=StarfallWardrobe.LegacyCount;
            var icon=Headshot(packStyle);
            float titleWidth=icon?354:440;
            if(icon)GUI.DrawTexture(new Rect(x+364,y,80,80),icon,ScaleMode.ScaleAndCrop);
            Text(T("outfit."+packStyle),x,y,titleWidth,42,29,Gold);
            string title=named?T("starfall.bio."+look.DefaultSkin):T("gear.player",T("role."+Me.role),Combat.Skill(Local));
            Text(title,x,y+46,titleWidth,36,19,Paper);
            Text(T(named?"starfall.hint."+packStyle:"gear.keep"),x,y+85,440,64,18,Paper);
            bool available=State.wardrobe.Owns(packStyle);
            if(available)
            {
                Text(T(Me.appearance==packStyle?"gear.equipped":look.Stage==0?"portrait.starter":"portrait.owned"),x,y+157,177,48,19,Green);
                if(named && CanInspect && Button(T(UsingPad?"portrait.padReplay":"portrait.replay"),x+207,y+159,239,44))
                    ReplayLook();
                OrderButton(x,y+229,446,GearAction.Clothes,"gear.style",packStyle);
                return;
            }
            Text(T("starfall.owner"),x,y+152,440,55,17,Green);
            Bar(x,y+222,446,58,Teal,7);
            Text(T("starfall.locked",T("starfall.lock."+packStyle)),x+8,y+222,430,58,17,Gold,true);
        }

        void GearDetail(float x,float y)
        {
            var gear=Me.gear;
            string arm=T(HuntMoves.Labels[packSlot]);
            if(packTab==0)
            {
                Text(arm,x,y,112,49,25,Paper);
                Text(T("gear.edge",gear.edge[packSlot],T("gear.rune."+(int)gear.marks[packSlot]),Me.level-1),
                    x+115,y,208,49,15,Green);
                if(Button(T(IsPinned(packSlot)?"portrait.pinned":"portrait.favorite",UsingPad?"Y":"P"),x+330,y+2,128,44))
                    TogglePinned();
                Text(T("gear.arm."+packSlot),x,y+49,458,62,19,Paper);
                if(packSlot==Me.weapon)Text(T("gear.quality"),x,y+114,458,48,16,Gold);
                else
                {
                    int diff=gear.edge[packSlot]-gear.edge[Me.weapon];
                    Text(T("portrait.compare",T(HuntMoves.Labels[Me.weapon]),diff.ToString("+0;-0;0")),x,y+112,458,24,16,Gold);
                    Text(T("portrait.power",Mathf.RoundToInt(100*gear.Sharpness(packSlot))),x,y+136,458,24,16,Green);
                }
                OrderButton(x,y+168,458,GearAction.Wear,"gear.change");
                OrderButton(x,y+251,222,GearAction.Temper,"gear.temper");
                OrderButton(x+236,y+251,222,GearAction.Repair,"gear.repair");
            }
            else if(packTab==1)
            {
                Text(T("gear.work",arm),x,y,437,57,24,Gold);
                Text(T("gear.hint."+packMark),x,y+66,445,76,20,Paper);
                bool made=gear.Own((Engraving)packMark);
                string status=made?T("gear.mold"):GearRules.Found(State,Me,(Engraving)packMark)?
                    T("gear.found"):T("gear.need",T("gear.clue."+packMark));
                Text(status,x,y+143,450,61,17,Green);
                OrderButton(x,y+239,458,GearAction.Engrave,packMark==0?"gear.remove":made?"gear.exchange":"gear.makeMark",packMark);
            }
            else if(packTab==2)
            {
                Text(T("gear.pin."+packPin),x,y,436,59,28,Gold);
                Text(T("gear.pinInfo."+packPin),x,y+70,447,99,20,Paper);
                string caption=packPin==0?"gear.remove":gear.Own((Brooch)packPin)?"gear.equipPin":"gear.makePin";
                OrderButton(x,y+238,458,GearAction.Pin,caption,packPin);
            }
        }

        void FoodPanel(float x,float y)
        {
            if(Station(Me)==GearPlace.Store)
            {
                Text(T("home.bank",State.oreBank,State.catchBank,State.mealBank),x,y,821,48,20,Gold);
                OrderButton(x,y+51,399,GearAction.Deposit,"gear.deposit");
                OrderButton(x+434,y+51,399,GearAction.Withdraw,"gear.withdraw");
                OrderButton(x,y+139,399,GearAction.StoreFish,"home.storeFish");
                OrderButton(x+434,y+139,399,GearAction.TakeFish,"home.takeFish");
                OrderButton(x,y+227,399,GearAction.StoreMeal,"home.storeMeal");
                OrderButton(x+434,y+227,399,GearAction.TakeMeal,"home.takeMeal");
                return;
            }
            Text(T("gear.bank"),x,y-8,821,43,19,Paper);
            Text(T("rod.count",Me.basket.Simple(Me.fish),Me.basket.copper,Me.basket.lights,
                Me.pole.caught,Me.pole.longest),x,y+26,824,30,17,Green);
            OrderButton(x,y+62,399,GearAction.Deposit,"gear.deposit");
            OrderButton(x+434,y+62,399,GearAction.Withdraw,"gear.withdraw");
            Text(T("gear.food"),x,y+152,821,48,19,Paper);
            OrderButton(x,y+222,399,GearAction.Barter,"gear.barter");
            OrderButton(x+434,y+222,399,GearAction.Cook,"gear.cook");
        }
    }
}
