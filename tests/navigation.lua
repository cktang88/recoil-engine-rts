
-- Appended only to the throwaway copy of strategy.lua. All messages go
-- through the production player handler. Recoil handles terrain, movement,
-- mounting, targeting and damage. Nothing teleports after deployment.
local S=Spring
local realStart,realFrame,realDamage=gadget.GameStart,gadget.GameFrame,gadget.UnitDamaged
local cases={}
local failed=false
local function check(c,ok,reason)
    if ok then return end
    failed=true
    S.Echo("NAV FAILURE",c.name,c.kind,reason)
end

local function lane(name,kind,x,z)
    local c={name=name,kind=kind,x=x,z=z,maxSide=0}
    cases[#cases+1]=c
    c.id=recruit(teams[0],name,x,z).id
    if kind=="block" then
        -- A move click on top of an inaccessible plateau must still bring
        -- the unit to the reachable ground near its base.
        S.LevelHeightMap(x+200,z-128,x+440,z+128,220)
        c.gx,c.gz,c.tolerance=x+304,z,190
    elseif kind=="corner" then
        -- The L has a short exit above and a long one below. The straight
        -- route is blocked, and the lower arm catches bad steering.
        S.LevelHeightMap(x+192,z-192,x+288,z+352,236)
        S.LevelHeightMap(x-64,z+256,x+288,z+352,236)
        c.gx,c.gz,c.tolerance=x+544,z,90
    else
        if kind=="shelf" then
            -- The cliff lip blocks the shot from the west. Walking closer
            -- makes the angle worse. Both units can fire from the north.
            S.LevelHeightMap(x+168,z-56,x+424,z+56,204)
        else
            S.LevelHeightMap(x+120,z-136,x+192,z+256,236)
        end
        c.enemy=create("generator",x+304,z,1)
    end
end

function gadget:GameStart()
    for _,id in ipairs(S.GetAllFeatures()) do S.DestroyFeature(id) end
    S.LevelHeightMap(0,0,Game.mapSizeX,Game.mapSizeZ,40)
    realStart(self)
    for side=0,1 do
        local t=teams[side]
        t.auto,t.nextBuild,t.mode=false,math.huge,doctrine.stop
        for _,id in ipairs(S.GetTeamUnits(side)) do
            if id~=t.hq then S.DestroyUnit(id,false,true) end
        end
    end
    for row,name in ipairs({"bastion","titan"}) do
        local z=row==1 and 816 or 5072
        lane(name,"wall",768,z)
        lane(name,"corner",2400,z)
        lane(name,"shelf",4160,z)
        lane(name,"block",5344,z)
    end
end

function gadget:UnitDamaged(id,def,team,damage,emp,weapon,pid,attacker,...)
    if realDamage then realDamage(self,id,def,team,damage,emp,weapon,pid,attacker,...) end
    for _,c in ipairs(cases) do
        if c.enemy==id and attacker==c.id and damage>0 and not c.hit then
            c.hit=S.GetGameFrame()
            S.Echo("NAV hit",c.name,c.kind,"frame",c.hit,"lateral travel",c.maxSide)
        end
    end
end

local function startCase(c)
    if c.enemy then
        check(c,S.GetUnitWeaponHaveFreeLineOfFire(c.id,1,c.enemy)==false,"missing obstruction")
        if c.kind=="shelf" then
            local _,wy=S.GetUnitWeaponVectors(c.id,1)
            check(c,S.GetUnitWeaponHaveFreeLineOfFire(c.id,1,c.x+304,wy,c.z-290,c.enemy),
                  "side firing position is blocked")
        end
        gadget:RecvLuaMsg("attack "..c.enemy.." "..c.id,0)
    else
        gadget:RecvLuaMsg("move "..c.gx.." "..c.gz.." "..c.id,0)
    end
end

function gadget:GameFrame(f)
    if f==20 then
        for _,c in ipairs(cases) do startCase(c) end
    end
    realFrame(self,f)
    if f<20 or f%15~=0 then return end
    for _,c in ipairs(cases) do
        local x,_,z=S.GetUnitPosition(c.id)
        if not c.hit then c.maxSide=math.max(c.maxSide,math.abs(z-c.z)) end
        if c.gx and not c.arrived and (x-c.gx)^2+(z-c.gz)^2<c.tolerance^2 then
            c.arrived=f
            S.Echo("NAV arrival",c.name,c.kind,"frame",f,"lateral travel",c.maxSide)
        end
        if f==1080 then
            if c.enemy then
                check(c,c.hit and c.hit>20 and c.maxSide>48,"no hit from a new angle")
            elseif c.kind=="corner" then
                -- ~800 units around the L, plus a generous turn allowance.
                check(c,c.arrived and c.arrived<=855 and c.maxSide>=192,"stalled at corner")
            else
                check(c,c.arrived and (x-c.gx)^2+(z-c.gz)^2<c.tolerance^2,"missed blocked goal")
            end
        end
    end
    if f==1080 then
        if not failed then S.Echo("NAV PASS") end
        S.GameOver({0})
    end
end
