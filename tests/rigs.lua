-- Replaces strategy.lua only in the throwaway copy made by tests/rigs.sh.
-- Force a direction reversal mid-salvo, then exercise the eight walkers.
function gadget:GetInfo()
    return {name="Rig exercise",layer=10,enabled=true}
end
if not gadgetHandler:IsSyncedCode() then return false end
local S=Spring
local works=VFS.Include("LuaRules/earthworks.lua")
local names={"strider","bastion","kiln","titan","mite","wisp","arc","lance","tempest","needle","citadel",
             "pike","jackal","lynx","locust","anvil","harrow","breaker","warden","skate","osprey"}
local ports={pike=2,anvil=2,breaker=3,warden=2,strider=2,bastion=2,kiln=2,titan=2,wisp=2,tempest=12}
local legs={mite=4,bastion=6,kiln=4,titan=2,strider=2,lynx=2,locust=6,harrow=4}
local ankle={mite=.57,bastion=2.2,kiln=1.65,titan=8,strider=3.1,lynx=1.86,locust=1.15,harrow=2.5}
local units,failed={},false
local stroke={titan=5.5,bastion=3.4,lance=5,citadel=1.5,
              pike=1,jackal=.7,lynx=.8,locust=.9,anvil=4,harrow=3.5,breaker=6,warden=1.5,skate=.6,osprey=1.4}

-- Subtract the fixed transverse offset of a paired or triple mount. Travel
-- stays measurable even while the whole mount slews to another target.
local function travel(u,index)
    local tube=u.parts[index==1 and "slide" or "slide"..index]
    local parent=u.parts[S.GetUnitPieceInfo(u.id,tube).parent]
    local x,y,z=S.GetUnitPiecePosition(u.id,tube)
    local a,b,c=S.GetUnitPiecePosition(u.id,parent)
    local offset=S.GetUnitPieceInfo(u.id,tube).offset
    return math.sqrt(math.max(0,(x-a)^2+(y-b)^2+(z-c)^2-offset[1]^2-offset[2]^2))
end

local function check(u,ok,reason)
    if ok then return end
    if not u.failure then S.Echo("RIG FAILURE",u.name,reason) end
    u.failure,failed=true,true
end

function gadget:Initialize()
    for i in pairs(WeaponDefs) do Script.SetWatchProjectile(i,true) end
end
function gadget:GameStart()
    for _,id in ipairs(S.GetAllFeatures()) do S.DestroyFeature(id) end
    S.LevelHeightMap(0,0,Game.mapSizeX,Game.mapSizeZ,40)
    S.SetGlobalLos(0,true)
    for i,name in ipairs(names) do
        local x,z=500+(i-1)%5*1090,500+math.floor((i-1)/5)*1080
        local id=S.CreateUnit(name,x,40,z,"south",0)
        units[id]={id=id,name=name,x=x,z=z,parts=S.GetUnitPieceMap(id),shots=0,
                   maxError=0,maxAngle=0,feet={},maxSlip=0,frames=0}
        S.GiveOrderToUnit(id,CMD.FIRE_STATE,{0},0)
        check(units[id],math.abs(S.GetGroundHeight(x,z)-40)<.01,"test floor not level")
    end
    S.CreateUnit("generator",3900,40,3900,"south",1)
end
function gadget:UnitPreDamaged() return 0,0 end

function gadget:ProjectileCreated(pid,owner)
    local u=units[owner]
    if not u then return end
    local piece=S.GetUnitRulesParam(owner,"testFlash")
    local index=u.shots%(ports[u.name] or 1)+1
    local name=index==1 and "muzzle" or "muzzle"..index
    check(u,piece==u.parts[name],"flash sequence expected "..name)
    if not piece then return end
    local mx,my,mz,dx,dy,dz=S.GetUnitPiecePosDir(owner,piece)
    local x,y,z=S.GetProjectilePosition(pid)
    local vx,vy,vz=S.GetProjectileVelocity(pid)
    local length=math.sqrt((dx^2+dy^2+dz^2)*(vx^2+vy^2+vz^2))
    local cosine=(dx*vx+dy*vy+dz*vz)/length
    local angle=math.deg(math.acos(math.max(-1,math.min(1,cosine))))
    local err=math.sqrt((mx-x)^2+(my-y)^2+(mz-z)^2)
    -- Paired barrels converge on the target. Tempest also has authored
    -- spread. None may send a projectile sideways while the mount turns.
    check(u,err<.01,"projectile detached from flash")
    check(u,length>0 and angle<=(u.name=="tempest" and 17 or 10),"launch angle "..angle)
    local frame=S.GetGameFrame()
    if frame<870 then
        local side=frame<240 and 1 or -1
        -- Test the actual 3D line of sight. A gunship pitching down at
        -- a steep angle can be on target with a very small horizontal dx.
        if UnitDefs[S.GetUnitDefID(owner)].canFly then
            local ax,ay,az=u.aimX-mx,40-my,u.z-mz
            local alignment=(ax*dx+ay*dy+az*dz)/math.sqrt(ax*ax+ay*ay+az*az)
            check(u,alignment>.98,"aircraft missed target direction "..alignment)
        else
            check(u,side*dx>.75,"fired before facing assigned target")
        end
        if side==1 then u.east=true else u.west=true end
    else
        check(u,dz<-.7,"missed rear target")
        u.rear=true
    end
    if u.parts.port then check(u,angle<2,"paired mount convergence "..angle) end
    u.maxError=math.max(u.maxError,err)
    u.maxAngle=math.max(u.maxAngle,angle)
    if stroke[u.name] and u.shots<(ports[u.name] or 1) then
        u.sampleAt,u.slide=frame+(stroke[u.name]>3 and 2 or 1),index
        if index==1 and stroke[u.name]>3 and u.name~="breaker" then u.first=frame end
    end
    u.shots=u.shots+1
end

local function sample(u,id,f)
    local planted={}
    for i=1,legs[u.name] do
        local foot=u.feet[i] or {contacts=0,lift=0}
        u.feet[i]=foot
        local part=u.parts["foot"..i]
        -- PiecePosition tracks the ankle pivot. PosDir tracks a real mesh
        -- vertex in world coordinates, including body bob and joint motion.
        local _,y=S.GetUnitPiecePosition(id,part)
        local x,_,z=S.GetUnitPiecePosDir(id,part)
        local h=y-ankle[u.name]
        planted[i]=math.abs(h)<.005
        check(u,h>-.025,"foot below floor")
        foot.lift=math.max(foot.lift,h)
        if f==700 then
            check(u,planted[i],"did not settle after Stop")
            check(u,foot.contacts>=4 and foot.lift>1,"missing stance or swing")
        elseif planted[i] and foot.planted then
            local slip=math.sqrt((x-foot.x)^2+(z-foot.z)^2)
            u.maxSlip=math.max(u.maxSlip,slip)
            foot.contacts=foot.contacts+1
        end
        foot.x,foot.z,foot.planted=x,z,planted[i]
    end
    check(u,planted[1] or planted[2],"no supporting foot")
    if legs[u.name]>=4 then
        check(u,planted[1]==planted[4] and planted[2]==planted[3],"diagonal timing")
    end
    if legs[u.name]==6 then
        check(u,planted[1]==planted[5] and planted[2]==planted[6],"tripod timing")
    end
    if f~=700 then u.frames=u.frames+1 end
end

function gadget:GameFrame(f)
    for _,u in pairs(units) do
        if u.name=="breaker" and (f==15 or f==700) then
            local _,base=S.GetUnitPiecePosition(u.id,u.parts.pitch)
            local _,tip=S.GetUnitPiecePosition(u.id,u.parts.muzzle)
            check(u,math.abs(tip-base-8.24)<.1,"siege mount did not return to elevated rest")
        elseif u.name=="breaker" then
            if f==725 then
                S.GiveOrderToUnit(u.id,CMD.MOVE,{u.x,40,u.z+425},0)
            elseif f==775 then
                local _,base=S.GetUnitPiecePosition(u.id,u.parts.pitch)
                check(u,math.abs(base-17)<.1,"mount not stowed for travel")
                for i=1,3 do check(u,math.abs(travel(u,i)-14.5)<.02,"tube not stowed") end
                S.GiveOrderToUnit(u.id,CMD.STOP,{},0)
            elseif f==855 then
                local _,base=S.GetUnitPiecePosition(u.id,u.parts.pitch)
                check(u,math.abs(base-25)<.1,"mount did not deploy")
                for i=1,3 do check(u,travel(u,i)<.01,"tube did not deploy") end
                u.z=select(3,S.GetUnitPosition(u.id))
            end
        elseif u.name=="harrow" then
            if f==700 then
                for i=1,2 do
                    local _,y=S.GetUnitPiecePosition(u.id,u.parts["edge"..i])
                    u["rim"..i]=y
                end
                S.SetUnitRulesParam(u.id,"braced",1)
            elseif f==730 or f==760 then
                for i=1,2 do
                    local _,y=S.GetUnitPiecePosition(u.id,u.parts["edge"..i])
                    local drop=u["rim"..i]-y
                    S.Echo("RIG shield",i,f,drop)
                    if f==730 then check(u,drop>10 and y>0,"plate did not fold past body drop")
                    else check(u,math.abs(drop)<.02,"plate did not return to travel") end
                end
                if f==730 then S.SetUnitRulesParam(u.id,"braced",0) end
            end
        end
        local amount=stroke[u.name]
        if f==u.sampleAt then
            local d=travel(u,u.slide)
            check(u,d>=amount*.95 and d<=amount+.05,"slide travel "..d)
            if u.slide==1 and ports[u.name] then
                check(u,travel(u,2)<.01,"other barrel moved")
            end
            u.tested=(u.tested or 0)+1
            S.Echo("RIG recoil",u.name,u.slide,d)
        elseif u.first and f==u.first+7 then
            local d=travel(u,1)
            check(u,d>.05 and d<amount*.75,"expected partial return at frame 7, got "..d)
        elseif u.first and f==u.first+16 then
            check(u,travel(u,1)<.01,"slow return after first shot")
        elseif f==700 and amount then
            check(u,u.tested==(ports[u.name] or 1),"missing recoil")
            for i=1,ports[u.name] or 1 do
                check(u,travel(u,i)<.01,"slide failed to return")
            end
        end
    end
    if f==20 or f==240 then
        for id,u in pairs(units) do
            local d=math.min(350,UnitDefs[S.GetUnitDefID(id)].maxWeaponRange*.7)
            u.aimX=u.x+d*(f==20 and 1 or -1)
            S.GiveOrderToUnit(id,CMD.ATTACK,{u.aimX,40,u.z},0)
        end
    elseif f==470 or f==610 then
        for id,u in pairs(units) do
            S.GiveOrderToUnit(id,CMD.STOP,{},0)
            if f==470 and legs[u.name] then
                S.GiveOrderToUnit(id,CMD.MOVE,{u.x,40,u.z+1250},0)
            end
        end
    elseif (f>=530 and f<610) or f==700 then
        for id,u in pairs(units) do
            if legs[u.name] then sample(u,id,f) end
        end
    elseif f==710 then
        -- The opening artillery order targeted bare rock east of the
        -- chassis. Measure the engine terrain itself after the barrage.
        for _,u in pairs(units) do
            if u.name=="breaker" then
                local low=40
                for x=u.x+250,u.x+450,8 do
                    for z=u.z-100,u.z+100,8 do
                        low=math.min(low,S.GetGroundHeight(x,z))
                    end
                end
                S.Echo("RIG impact crater depth",40-low)
                check(u,low<39.9,"artillery did not deform terrain")
            end
        end
    elseif f==720 then
        local t={name="earthworks",team=1,cash=works.cost}
        local ok,reason=works.start(t,"raise",3640,3760)
        check(t,ok and t.cash==0,reason)
    elseif f>720 and f<=840 and f%15==0 then
        works.tick()
    elseif f==855 then
        local t={name="earthworks"}
        local y=S.GetGroundHeight(3640,3760)
        check(t,y>70 and y<73,"rise missing "..y)
        works.reset()
        check(t,math.abs(S.GetGroundHeight(3640,3760)-40)<.01,"failed to reset height")
        S.Echo("RIG raised and reset terrain",y)
    elseif f==870 then
        -- Exercise the unit target path and a turn to face directly behind.
        for id,u in pairs(units) do
            local d=math.min(310,UnitDefs[S.GetUnitDefID(id)].maxWeaponRange*.74)
            local x,_,z=S.GetUnitPosition(id)
            u.target=S.CreateUnit("generator",x,40,z-d,"south",1)
            S.GiveOrderToUnit(id,CMD.ATTACK,{u.target},0)
        end
        for _,u in pairs(units) do
            local _,_,_,_,_,forward=S.GetUnitPiecePosDir(u.id,u.parts.muzzle)
            local _,_,front=S.GetUnitDirection(u.id)
            if legs[u.name] then check(u,math.abs(forward-(u.name=="lynx" and math.cos(1.18) or 1))<.03 and front>.97,"turret did not recenter") end
        end
    elseif f==1110 then
        S.RevertHeightMap(0,0,Game.mapSizeX,Game.mapSizeZ,1)
        for _,u in pairs(units) do
            check(u,u.east and u.west and u.rear,"missing target direction")
            check(u,u.shots>=(ports[u.name] or 1),"unused port")
            if legs[u.name] then
                check(u,u.frames==80 and u.maxSlip<.15,"stance drift "..u.maxSlip)
                S.Echo("RIG walking",u.name,u.frames,u.maxSlip)
            end
            S.Echo("RIG launches",u.name,u.shots,u.maxError,u.maxAngle)
        end
        if not failed then S.Echo("RIG PASS") end
        S.GameOver({0})
    end
end
