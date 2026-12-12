
-- Appended to the test copy of strategy.lua. Observe Recoil's launches,
-- damage and travel directly, independently of the planner's internal state.
local S=Spring
local realStart,realFrame=gadget.GameStart,gadget.GameFrame
local realLaunch,realDamage=gadget.ProjectileCreated,gadget.UnitDamaged
local shots,targets,duels,group={},{},{},{}
local failed=false
local function check(ok,reason)
    if ok then return end
    failed=true
    S.Echo("COORD FAILURE",reason)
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
    for i=1,2 do
        shots[i]={id=recruit(teams[0],"bastion",848,1872+(i==1 and -40 or 40)).id}
    end
    -- The nearest unclaimed relay is east of the active Needle. Continuing
    -- to advance on that relay cannot be mistaken for falling back.
    for i,mode in ipairs({"capture","stop"}) do
        local x=i==1 and 3300 or 4720
        duels[i]={id=recruit(teams[0],"needle",x,1872).id,mode=mode,x=x,retreat=0,drift=0}
    end
    for i,name in ipairs({"wisp","titan","bastion","arc"}) do
        local id=recruit(teams[0],name,1200,5000+(i-2)*120).id
        group[i]={id=id,name=name,speed=S.GetUnitMoveTypeData(id).maxSpeed}
    end
end

local function startCoordination()
    -- Both Bastions have the same closest one-hit kill. The alternative
    -- is in range of both and outside the other's splash radius.
    for i,p in ipairs({{1072,1872},{1120,2016}}) do
        targets[i]=create("generator",p[1],p[2],1)
        S.SetUnitHealth(targets[i],100)
        for _,s in ipairs(shots) do
            check(S.GetUnitWeaponTestRange(s.id,1,targets[i]) and
                  S.GetUnitWeaponHaveFreeLineOfFire(s.id,1,targets[i]),"generator out of reach")
        end
    end
    gadget:RecvLuaMsg("capture "..shots[1].id.." "..shots[2].id,0)
    for _,d in ipairs(duels) do
        d.enemy=create("kiln",d.x+240,1872,1)
        order(d.enemy,CMD.FIRE_STATE,{0},0)
        order(d.enemy,CMD.MOVE_STATE,{0},0)
        gadget:RecvLuaMsg(d.mode.." "..d.id,0)
    end
    local msg="move 2200 5000"
    for _,u in ipairs(group) do msg=msg.." "..u.id end
    gadget:RecvLuaMsg(msg,0)
end

function gadget:ProjectileCreated(pid,owner,weapon)
    if realLaunch then realLaunch(self,pid,owner,weapon) end
    for _,s in ipairs(shots) do
        if owner==s.id and not s.launch then
            s.launch=S.GetGameFrame()
            local kind,target=S.GetProjectileTarget(pid)
            if kind==string.byte("u") then s.target=target end
            S.Echo("COORD launch",owner,"at",s.target,"frame",s.launch)
        end
    end
end

function gadget:UnitDamaged(id,def,team,damage,emp,weapon,pid,attacker,...)
    if realDamage then realDamage(self,id,def,team,damage,emp,weapon,pid,attacker,...) end
    for _,d in ipairs(duels) do
        if id==d.enemy and attacker==d.id and damage>0 and not d.hit then
            d.hit=S.GetGameFrame()
            S.Echo("COORD hit",d.mode,"frame",d.hit)
        end
    end
end

local function checkVolley()
    local a,b=shots[1],shots[2]
    check((a.target==targets[1] and b.target==targets[2]) or
          (b.target==targets[1] and a.target==targets[2]),"first salvo did not split")
    check(a.launch and b.launch and math.abs(a.launch-b.launch)<30,"late or missing launch")
    for _,id in ipairs(targets) do
        check(S.GetUnitIsDead(id)~=false,"generator survived first salvo")
    end
end

function gadget:GameFrame(f)
    if f==15 then startCoordination() end
    realFrame(self,f)
    if f<15 then return end
    if f==65 then checkVolley() end
    if f<=165 then
        for _,d in ipairs(duels) do
            local x,_,z=S.GetUnitPosition(d.id)
            if d.hit then d.retreat=math.max(d.retreat,d.x-x) end
            d.drift=math.max(d.drift,math.sqrt((x-d.x)^2+(z-1872)^2))
            if f==165 then
                S.Echo("COORD Needle",d.mode,"retreat",d.retreat,"drift",d.drift)
                check(d.hit,"Needle failed to engage on "..d.mode)
                if d.mode=="stop" then
                    check(d.drift<10,"Hold moved a Needle")
                else
                    check(d.retreat>75,"Needle did not kite during reload")
                end
            end
        end
    end
    for _,u in ipairs(group) do
        local x,_,z=S.GetUnitPosition(u.id)
        if not u.arrived and (x-2200)^2+(z-5000)^2<150^2 then
            u.arrived=f
            S.Echo("COORD arrival",u.name,"frame",f)
        end
    end
    if f==990 then
        -- Count front and rear ranks entering the area, not four units
        -- stacked on a point. The Titan needs ~607 frames to cover 850 units.
        local first,last=math.huge,0
        for _,u in ipairs(group) do
            check(u.arrived,u.name.." missed the formation")
            check(math.abs(S.GetUnitMoveTypeData(u.id).maxSpeed-u.speed)<.1,
                  u.name.." still speed-limited after the move")
            if u.arrived and u.name~="arc" then
                first,last=math.min(first,u.arrived),math.max(last,u.arrived)
            end
        end
        check(first>=515 and last-first<=105,"ground column arrived piecemeal")
        check(group[4].arrived and group[4].arrived<350,"aircraft paced to ground units")
        local selection=" "..group[1].id.." "..group[2].id.." "..group[3].id
        self:RecvLuaMsg("assault"..selection,0)
        check(S.GetUnitCurrentCommand(group[1].id)==CMD.MOVE,"Strike skipped formation march")
        check(S.GetUnitMoveTypeData(group[1].id).maxSpeed<60,"Strike failed to pace Wisp")
        self:RecvLuaMsg("retreat"..selection,0)
        check(math.abs(S.GetUnitMoveTypeData(group[1].id).maxSpeed-group[1].speed)<.1,
              "Recall retained march speed")
    elseif f==1020 then
        for i=1,3 do
            local cmd,_,_,gx,_,gz=S.GetUnitCurrentCommand(group[i].id)
            check(cmd==CMD.MOVE and (gx-cfg.bases[0][1])^2+(gz-cfg.bases[0][2])^2<210^2,
                  "Recall failed to turn the squad home")
        end
        if not failed then S.Echo("COORD PASS") end
        S.GameOver({0})
    end
end
