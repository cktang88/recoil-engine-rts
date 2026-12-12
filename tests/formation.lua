-- Run the same destination solver used by the synced strategy gadget.
local root="games/CalderaCommand.sdd/"
VFS={Include=function(path) return dofile(root..path) end}
Game={mapSizeX=6144,mapSizeZ=6144,gameSpeed=30}
local cfg=VFS.Include("config.lua")
local formation=VFS.Include("LuaRules/formation.lua")
local assign=formation.assign
local positions={}
Spring={GetUnitPosition=function(id) local p=positions[id] return p[1],0,p[2] end}
local function add(group,name,x,z)
    local id=100+#group
    group[#group+1]={id=id,name=name,team=0}
    positions[id]={x,z}
end
local function close(a,b) assert(math.abs(a-b)<.0001,tostring(a).." vs "..tostring(b)) end
local function verify(group,...)
    local reverse={}
    for i,u in ipairs(group) do reverse[#group+1-i]=u end
    local targets=assign(group,...)
    local again=assign(reverse,...)
    assert(#targets==#group)
    for i,u in ipairs(group) do
        local p,q=targets[i],again[#group+1-i]
        assert(u==reverse[#group+1-i],"changed the source roster")
        close(p[1],q[1])
        close(p[2],q[2])
        local margin=math.max(32,cfg.roster[u.name].radius)
        assert(p[1]>=margin-.001 and p[1]<=Game.mapSizeX-margin+.001,"x outside map")
        assert(p[2]>=margin-.001 and p[2]<=Game.mapSizeZ-margin+.001,"z outside map")
        for j=1,i-1 do
            local r=cfg.roster[u.name].radius+cfg.roster[group[j].name].radius+12
            local x,z=p[1]-targets[j][1],p[2]-targets[j][2]
            assert(x*x+z*z>=r*r-.001,"overlapping hulls")
        end
    end
    return targets
end

assert(#assign({},10,10)==0)
local group={}
add(group,"titan",900,900)
local single=assign(group,501,604)
close(single[1][1],501)
close(single[1][2],604)
local middle=assign(group,400,600,900,1000)
close(middle[1][1],650)
close(middle[1][2],800)

-- Even when the artillery starts nearer the destination the screen must
-- face the direction of travel, including off-axis and reverse orders.
group={}
for _,name in ipairs({"lance","mender","bastion","mite","titan","tempest"}) do
    local i=#group
    add(group,name,1500+(i-2.5)*65,1500+(2.5-i)*85)
end
for _,d in ipairs({{1,0},{-1,0},{0,1},{0,-1},{.6,.8}}) do
    local x,z=1500+800*d[1],1500+800*d[2]
    local p=verify(group,x,z)
    for i,u in ipairs(group) do
        local facing=(p[i][1]-x)*d[1]+(p[i][2]-z)*d[2]
        if i>=3 and i<=5 then assert(facing>0,u.name.." was not at front")
        else assert(facing<0,u.name.." was not at rear") end
    end
end

-- Long fronts keep endpoints, center and lateral order on a diagonal.
group={}
add(group,"bastion",1800,1300)
add(group,"mite",1200,800)
add(group,"strider",1500,1000)
local p=verify(group,2000,1700,2600,2300)
local reverse=verify(group,2600,2300,2000,1700)
for i,x in ipairs({2600,2000,2300}) do
    close(p[i][1],x)
    close(p[i][2],x-300)
    close(reverse[i][1],p[i][1])
    close(reverse[i][2],p[i][2])
end
-- A heavy pair gets enough room without pushing the tiny unit off its line.
group={}
add(group,"titan",300,600)
add(group,"titan",500,600)
add(group,"mite",700,600)
p=verify(group,500,900,720,900)
close(p[1][1],500)
close(p[3][1],720)
for _,slot in ipairs(p) do close(slot[2],900) end

-- A wide line moving forward should fold into multiple ranks without
-- swapping the soldiers from the two flanks through the center.
group={}
for i=1,12 do add(group,"strider",1000+(i-6.5)*70,1000) end
p=verify(group,1000,1800)
for i=1,#p do assert((p[i][1]-1000)*(i-6.5)>0,"crossed the centerline") end

-- Stress the shared cap with coincident starts, cramped, long and
-- degenerate drags, and orders against all four edges.
for _,mixed in ipairs({false,true}) do
    group={}
    for i=1,cfg.frontierLimit do
        add(group,mixed and cfg.units[(i-1)%#cfg.units+1] or "titan",3000,3000)
    end
    verify(group,3000,3000)
    verify(group,3000,3000,3000,3000)
    verify(group,0,0,6144,6144)
    verify(group,0,0,6144,425)
    for _,x in ipairs({0,6144}) do
        for _,z in ipairs({0,6144}) do
            verify(group,x,z)
            verify(group,x,z,x+4,z+8)
            verify(group,x,z,x,6144-z)
        end
    end
end
print("Travel-oriented ranks, hull clearance, drag fronts, edges and selection order passed")

-- Fast units with different distances should arrive with the Titan.
-- Aircraft and a distant reinforcement are outside this local group.
group={}
add(group,"titan",700,1000)
add(group,"mite",700,1200)
add(group,"wisp",700,1400)
add(group,"arc",700,1450)
add(group,"strider",700,3800)
local slots={{1540,1000},{1540,1200},{1960,1400},{5000,1450},{5400,3800}}
formation.pace(group,slots) -- minimal engine mock without MoveCtrl
local titan,mite,wisp,arc,strider=unpack(group)
local speed={[titan.id]=42,[mite.id]=176,[wisp.id]=132,[arc.id]=156,[strider.id]=90}
local function checkSpeeds(m,w)
    close(speed[titan.id],42)
    close(speed[mite.id],m)
    close(speed[wisp.id],w)
    close(speed[arc.id],156)
    close(speed[strider.id],90)
end
CMD={MOVE=10,STOP=0}
local command,enemies=CMD.MOVE,{}
Spring.GetGameFrame=function() return 20 end
Spring.GetUnitCurrentCommand=function() return command end
Spring.GetUnitsInCylinder=function(x,z,r,team)
    assert(team==1)
    return enemies
end
Spring.GetUnitMoveTypeData=function(id)
    return {name=id==arc.id and "gunship" or "ground",maxSpeed=speed[id]}
end
Spring.MoveCtrl={SetGroundMoveTypeData=function(id,key,v)
    assert(key=="maxSpeed" and id~=arc.id)
    speed[id]=v
end}
formation.pace(group,slots)
checkSpeeds(42,63)
formation.pace(group,slots) -- repeated order must never ratchet speed down
checkSpeeds(42,63)
assert(not titan.pace and not arc.pace and not strider.pace)
formation.tick(mite,900,1200,320) -- 640 units in ten seconds after a detour
formation.tick(wisp,1400,1400,320) -- already ahead, no further brake
checkSpeeds(64,63)
formation.tick(mite,900,1200,530) -- can't catch up at normal speed
formation.tick(wisp,1940,1400,530) -- at destination
checkSpeeds(176,132)

formation.pace(group,slots)
formation.tick(mite,700,1200,620) -- expired
command=CMD.STOP
formation.tick(wisp,710,1400,35)
checkSpeeds(176,132)
command=CMD.MOVE
formation.pace(group,slots)
mite.repair=true
formation.tick(mite,710,1200,35)
checkSpeeds(176,63)
enemies={456}
formation.tick(wisp,710,1400,35)
checkSpeeds(176,132)
mite.repair=false
formation.pace(group,slots) -- a new order under fire remains full speed
checkSpeeds(176,132)
enemies={}
formation.pace(group,slots)
checkSpeeds(42,63)
formation.release(wisp)
formation.pace({mite},{slots[2]}) -- an individual move cancels pacing
checkSpeeds(176,132)
print("Shared arrival, detour recovery, combat, cancellation and speed restoration passed")

-- Keep ground slots outside structures and off new cliffs in both preview
-- and simulation. The building sits in the middle of the drawn line.
group={}
add(group,"mite",700,450)
add(group,"bastion",900,500)
add(group,"titan",1100,550)
positions[999]={1600,1500}
UnitDefs={[999]={name="citadel"}}
Spring.GetUnitDefID=function(id) return id end
Spring.GetGroundHeight=function() return 0 end
Spring.TestMoveOrder=function(def,x,y,z) return x>1340 end
Spring.GetUnitsInCylinder=function() return {999} end
local clear=verify(group,1300,1500,1900,1500)
for i,p in ipairs(clear) do
    assert(p[1]>1340,"cliff slot")
    assert((p[1]-1600)^2+(p[2]-1500)^2>(cfg.roster[group[i].name].radius+100)^2,"building slot")
end
print("Blocked group slots shifted to clear ground")
