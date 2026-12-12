
-- Appended to a disposable copy of strategy.lua. Exercise the normal unit
-- scripts, economy, pathfinder, targeting and both autonomous commanders.
local S=Spring
local start,frame,damage=gadget.GameStart,gadget.GameFrame,gadget.UnitDamaged
local deployed,travelled,hits={},{},{[0]=0,[1]=0}
local rows,cols=40,15
local first,last=15,915
local classes={"mite","wisp","strider","kiln","needle","bastion","lance","arc",
               "mender","aegis","tempest","titan","mite","strider","wisp",
               "pike","jackal","lynx","locust","anvil","harrow","breaker","warden","skate","osprey"}

function gadget:GameStart()
    -- A level staging field removes collisions with random scenery on spawn.
    -- Everything after deployment uses ordinary simulation and movement.
    for _,id in ipairs(S.GetAllFeatures()) do S.DestroyFeature(id) end
    S.LevelHeightMap(0,0,Game.mapSizeX,Game.mapSizeZ,40)
    start(self)
    difficulty=3
    for side=0,1 do
        local t=teams[side]
        for _,id in ipairs(S.GetTeamUnits(side)) do
            if id~=t.hq then S.DestroyUnit(id,false,true) end
        end
        t.mode=doctrine.capture
        for row=1,rows do
            for col=1,cols do
                local name=classes[1+(col-1+row*4)%#classes]
                local x=Game.mapSizeX*.5+(side*2-1)*(365+(col-1)*110)
                local z=Game.mapSizeZ*.5+(row-(rows+1)*.5)*120
                local u=recruit(t,name,x,z)
                deployed[u.id]={x=x,z=z,u=u}
            end
        end
        assert(#t.army==rows*cols,"incorrect team size")
    end
end

function gadget:UnitDamaged(id,def,team,amount,emp,weapon,pid,attacker,...)
    if damage then damage(self,id,def,team,amount,emp,weapon,pid,attacker,...) end
    local u=soldiers[attacker]
    if u and team~=u.team and amount>0 then hits[u.team]=hits[u.team]+1 end
end

function gadget:GameFrame(f)
    if f==first then
        S.Echo("SCALE start",rows*cols*2,"units",last-first,"frames")
        -- Use the full player selection payload, not the empty all-units
        -- shorthand, to catch command truncation above the old 1 KiB limit.
        local selection={}
        for i,u in ipairs(teams[0].army) do selection[i]=u.id end
        self:RecvLuaMsg("line 2280 1152 2280 4992 "..table.concat(selection," "),0)
        for _,u in ipairs(teams[0].army) do
            assert(u.manual and u.manual.cmd==CMD.MOVE,"large formation order dropped")
        end
    elseif f==first+90 then
        self:RecvLuaMsg("capture",0)
    end
    frame(self,f)
    if f%60==0 then
        for id,d in pairs(deployed) do
            if not travelled[id] and soldiers[id]==d.u then
                local x,_,z=S.GetUnitPosition(id)
                if (x-d.x)^2+(z-d.z)^2>100^2 then travelled[id]=true end
            end
        end
    end
    if f>first and f<last and (f-first)%150==0 then
        S.Echo("SCALE sample",(f-first)/30,"seconds",#teams[0].army+#teams[1].army,"units")
    end
    if f==last then
        local moved=0
        for _ in pairs(travelled) do moved=moved+1 end
        S.Echo("SCALE finish",moved,"moved",hits[0],hits[1],"hits",
               #teams[0].army+#teams[1].army,"remaining")
        if moved<rows*cols or hits[0]<10 or hits[1]<10 then
            S.Echo("SCALE FAILURE insufficient movement or combat")
        else
            S.Echo("SCALE PASS")
        end
        S.GameOver({0})
    end
end
