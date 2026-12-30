using System;
using UnityEngine;
using static UnityEngine.Mathf;

namespace Windpost
{
    public enum Engraving { Plain, Tide, Ember, Storm, Star, Grove }
    public enum Brooch { None, Fin, Feather, Anchor }
    public enum GearAction
    {
        None, Wear, Temper, Repair, Engrave, Pin, Clothes, Deposit, Withdraw, Barter, Cook,
        StoreFish, TakeFish, StoreMeal, TakeMeal
    }
    public enum GearPlace { Road, Smith, Kitchen, Store, Wardrobe, Market }

    [Serializable]
    public sealed class HuntGear
    {
        public int[] edge={100,100,100,100,100,100};
        public Engraving[] marks=new Engraving[6];
        public Brooch pin;
        public int patterns=1,hardware=1,revision;
        public bool Own(Engraving mark)=>(patterns&(1<<(int)mark))!=0;
        public bool Own(Brooch item)=>(hardware&(1<<(int)item))!=0;
        public bool Valid()
        {
            if(edge?.Length!=6 || marks?.Length!=6 || (uint)pin>3 || !Own(pin) ||
                (uint)patterns>63 || (patterns&1)==0 || (uint)hardware>15 || (hardware&1)==0 ||
                revision<0 || revision==int.MaxValue)return false;
            for(int i=0;i<6;i++)
                if((uint)edge[i]>100 || (uint)marks[i]>5 || !Own(marks[i]))return false;
            return true;
        }
        public void Wear(int w,int amount)=>edge[w]=Max(0,edge[w]-amount);
        public float Sharpness(int w)=>edge[w]==0?.7f:edge[w]<20?.88f:1;
        public Engraving Mark(int w)=>edge[w]>0?marks[w]:Engraving.Plain;
    }

    [Serializable]
    public struct GearOrder
    {
        public GearAction action;
        public int slot,item,revision;
        public bool shared;
        public bool Valid=>(uint)action<=(uint)GearAction.TakeMeal && (uint)slot<6 &&
            (action==GearAction.Clothes?StarfallWardrobe.Known(item):(uint)item<6) &&
            (action!=GearAction.Pin || item<=3) && revision>=0;
    }

    public static class GearRules
    {
        public static bool Found(HuntState s,Hunter h,Engraving mark)=>mark switch {
            Engraving.Tide=>s.stage>=2,
            Engraving.Ember=>h.level>=2,
            Engraving.Storm=>s.fight.enemies[2].hp<=0,
            Engraving.Star=>s.stage>=10,
            Engraving.Grove=>s.homeAt>0,
            _=>mark==Engraving.Plain
        };

        public static int Price(HuntGear gear,GearOrder order)=>order.action switch {
            GearAction.Repair or GearAction.Temper=>1,
            GearAction.Engrave=>gear.Own((Engraving)order.item)?0:1,
            GearAction.Pin=>gear.Own((Brooch)order.item)?0:1,
            _=>0
        };

        public static string Check(HuntState s,int seat,GearOrder order,GearPlace place)
        {
            if(!order.Valid || order.action==GearAction.None)return "gear.invalid";
            var h=s.players[seat];
            var gear=h.gear;
            if(!h.active || h.hp<=0 || h.boat || h.slide>0 || h.swimming || h.scrambling)return "gear.busy";
            if(gear.revision!=order.revision)return "gear.changed";
            var cmd=order.action;
            bool forging=cmd==GearAction.Temper || cmd==GearAction.Repair || cmd==GearAction.Engrave ||
                cmd==GearAction.Barter || cmd==GearAction.Pin && Price(gear,order)>0;
            if(forging && place!=GearPlace.Smith && !(cmd==GearAction.Barter && place==GearPlace.Market))
                return "gear.needForge";
            if(cmd==GearAction.Cook && place!=GearPlace.Kitchen)return "gear.needKitchen";
            if(cmd>=GearAction.StoreFish && place!=GearPlace.Store)return "home.needStore";
            if(s.fight.duel[seat].cut!=Cut.Idle)return "gear.busy";
            switch(cmd)
            {
                case GearAction.Clothes when !s.wardrobe.Owns(order.item):
                    return "starfall.lock."+order.item;
                case GearAction.Wear when h.weapon==order.slot:
                case GearAction.Clothes when h.appearance==order.item:
                case GearAction.Pin when gear.pin==(Brooch)order.item:
                case GearAction.Engrave when gear.marks[order.slot]==(Engraving)order.item:
                    return "gear.equipped";
                case GearAction.Engrave when !Found(s,h,(Engraving)order.item):
                    return "gear.find";
                case GearAction.Temper when h.level>=5:
                    return "keep.max";
                case GearAction.Repair when gear.edge[order.slot]==100:
                    return "gear.intact";
                case GearAction.Deposit when h.ore<1:
                    return "keep.noore";
                case GearAction.Withdraw when s.oreBank<1:
                    return "gear.noBank";
                case GearAction.Barter when h.fish<2:
                case GearAction.StoreFish when h.fish<1:
                case GearAction.Cook when h.fish<1:
                    return "gear.noFish";
                case GearAction.StoreMeal when h.supplies<1:
                    return "home.noMeal";
                case GearAction.TakeFish when s.catchBank<1:
                case GearAction.TakeMeal when s.mealBank<1:
                    return "home.empty";
                case GearAction.StoreFish when s.catchBank>=HuntState.MaxStock:
                case GearAction.StoreMeal when s.mealBank>=HuntState.MaxStock:
                case GearAction.TakeFish when h.fish>=HuntState.MaxStock:
                case GearAction.TakeMeal when h.supplies>=HuntState.MaxStock:
                case GearAction.Deposit when s.oreBank>=HuntState.MaxStock:
                case GearAction.Withdraw when h.ore>=HuntState.MaxStock:
                case GearAction.Barter when h.ore>=HuntState.MaxStock:
                case GearAction.Cook when h.supplies>HuntState.MaxStock-2:
                    return "gear.full";
            }
            if(Price(gear,order)>h.ore+(order.shared?s.oreBank:0))return "keep.noore";
            return null;
        }

        // Only the host reaches this point. Inventory and shared stock change together.
        public static bool Apply(HuntState s,int seat,GearOrder order,GearPlace place,out string message)
        {
            message=Check(s,seat,order,place);
            if(message!=null)return false;
            var h=s.players[seat];
            var gear=h.gear;
            int cost=Price(gear,order);
            int personal=Min(h.ore,cost);
            h.ore-=personal;
            s.oreBank-=cost-personal;
            switch(order.action)
            {
                case GearAction.Wear:
                    h.weapon=order.slot;
                    s.fight.duel[seat].Interrupt();
                    message="gear.held";
                    break;
                case GearAction.Clothes:
                    h.appearance=order.item;
                    message="gear.dressed";
                    break;
                case GearAction.Temper:
                    h.level++;
                    message="keep.strong";
                    break;
                case GearAction.Repair:
                    gear.edge[order.slot]=100;
                    message="gear.fixed";
                    break;
                case GearAction.Engrave:
                    gear.patterns|=1<<order.item;
                    gear.marks[order.slot]=(Engraving)order.item;
                    message=order.item==0?"gear.removed":"gear.cut";
                    break;
                case GearAction.Pin:
                    gear.hardware|=1<<order.item;
                    gear.pin=(Brooch)order.item;
                    message=order.item==0?"gear.removed":"gear.pinned";
                    break;
                case GearAction.Deposit:
                    h.ore--;s.oreBank++;
                    message="stored";
                    break;
                case GearAction.Withdraw:
                    h.ore++;s.oreBank--;
                    message="taken";
                    break;
                case GearAction.Barter:
                    h.EatFish();h.EatFish();h.ore++;
                    message="gear.sold";
                    break;
                case GearAction.Cook:
                    h.EatFish();h.supplies+=2;
                    message="gear.cooked";
                    break;
                case GearAction.StoreFish:
                    s.catchLot.Put(ref s.catchBank,h.basket.Take(ref h.fish));
                    message="home.store";break;
                case GearAction.StoreMeal:h.supplies--;s.mealBank++;message="home.store";break;
                case GearAction.TakeFish:
                    h.basket.Put(ref h.fish,s.catchLot.Take(ref s.catchBank));
                    message="home.take";break;
                case GearAction.TakeMeal:h.supplies++;s.mealBank--;message="home.take";break;
            }
            if(cost>0 || order.action==GearAction.Engrave)
            {
                s.keep.strikes=(s.keep.strikes+1)%HuntState.MaxStock;
                if(h.pos.y>405)s.keep.forged=s.time;
            }
            gear.revision=gear.revision>=int.MaxValue-2?0:gear.revision+1;
            return true;
        }
    }
}
