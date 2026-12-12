-- Drive the actual synced gadget through its player protocol, with a minimal
-- stationary world. Full physics and autonomous play are covered by skirmish.sh.
local root="games/CalderaCommand.sdd/"
local rules,units,last,frame={},{},0,0
local function noop() end
gadget={}
gadgetHandler={IsSyncedCode=function() return true end}
VFS={Include=function(path) return dofile(root..path) end}
Game={mapSizeX=6144,mapSizeZ=6144}
CMD={MOVE=1,FIGHT=2,STOP=3,ATTACK=4,GUARD=5,MOVE_STATE=6,FIRE_STATE=7}
local cfg=VFS.Include("config.lua")
function lowerkeys(t) return t end
local defs=VFS.Include("units/fleet.lua")
UnitDefs={}
for name,def in pairs(defs) do UnitDefs[name]={name=name,canFly=def.canFly} end
Spring={
    GetUnitDefID=function(id) return units[id].name end,
    GetUnitVelocity=function(id) return units[id].vx or 0,0,0 end,
    GetUnitRulesParam=function(id,k) return units[id][k] end,
    GetModOptions=function() return {} end,
    GetPlayerInfo=function(p) return "tester",true,false,p end,
    GetGaiaTeamID=function() return 2 end,
    GetGameFrame=function() return frame end,
    GetGroundHeight=function() return 0 end,
    SetGameRulesParam=function(k,v) rules[k]=v end,
    GetGameRulesParam=function(k) return rules[k] end,
    SetUnitRulesParam=function(id,k,v) units[id][k]=v end,
    GetUnitPosition=function(id) local u=units[id] return u.x,0,u.z end,
    GetUnitTeam=function(id) return units[id] and units[id].team end,
    GetUnitIsDead=function(id) return units[id]==nil end,
    GetUnitHealth=function(id) local u=units[id] return u.hp,u.max end,
    SetUnitHealth=function(id,hp) units[id].hp=hp end,
    GetUnitCommandCount=function() return 1 end,
    GetUnitIsStunned=function(id) return units[id].stunned end,
    GiveOrderToUnit=function(id,cmd,params) units[id].cmd,units[id].params=cmd,params end,
    CreateUnit=function(name,x,y,z,dir,team)
        last=last+1
        local max=assert(defs[name],name).health
        units[last]={id=last,team=team,name=name,x=x,z=z,hp=max,max=max}
        return last
    end,
    DestroyUnit=function(id)
        gadget:UnitDestroyed(id,nil,units[id].team)
        units[id]=nil
    end,
    GetUnitsInCylinder=function(x,z,r,team)
        local ids={}
        for id,u in pairs(units) do
            if (team==nil or u.team==team) and (x-u.x)^2+(z-u.z)^2<=r*r then ids[#ids+1]=id end
        end
        return ids
    end,
    GetTeamUnits=function(team) return Spring.GetUnitsInCylinder(0,0,Game.mapSizeX+Game.mapSizeZ,team) end,
    RevertHeightMap=noop, SetUnitBlocking=noop, SetUnitNeutral=noop, SetGlobalLos=noop, SetUnitAlwaysVisible=noop,
}
local function send(msg) gadget:RecvLuaMsg(msg,0) end
local function tick(seconds)
    for _=1,seconds*2 do frame=frame+15 gadget:GameFrame(frame) end
end
dofile(root.."LuaRules/Gadgets/strategy.lua")
gadget:GameStart()
return {cfg=cfg,units=units,rules=rules,send=send,tick=tick}
