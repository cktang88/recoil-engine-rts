-- Simulate the corner-height API on a rectangular map. The engine handles
-- path and normal updates at the end of SetHeightMapFunc.
Game={mapSizeX=2048,mapSizeZ=1024}
UnitDefs={
    {name="strider",canMove=true},
    {name="arc",canMove=true,canFly=true},
    {name="factory",canMove=false,xsize=16,zsize=16},
    {name="relay",canMove=false,xsize=4,zsize=4},
}
local units,map={},{}
local function key(x,z)
    assert(x>=0 and z>=0 and x<=Game.mapSizeX and z<=Game.mapSizeZ)
    assert(x%8==0 and z%8==0)
    return z*(Game.mapSizeX+1)+x
end
local function get(x,z) return map[key(x,z)] or 40 end
local writing=false
Spring={
    GetUnitsInCylinder=function(x,z,r)
        local ids={}
        for i,u in ipairs(units) do
            if (x-u.x)^2+(z-u.z)^2<=r*r then ids[#ids+1]=i end
        end
        return ids
    end,
    GetUnitPosition=function(i) return units[i].x,0,units[i].z end,
    GetUnitTeam=function(i) return units[i].team end,
    GetUnitDefID=function(i) return units[i].def end,
    GetGroundHeight=get,
    SetHeightMapFunc=function(f,...)
        assert(not writing)
        writing=true
        f(...)
        writing=false
    end,
    SetHeightMap=function(x,z,h)
        assert(writing and h>=2)
        map[key(x,z)]=h
    end,
}
local works=dofile("games/CalderaCommand.sdd/LuaRules/earthworks.lua")
local t={team=0,cash=1000}
local function reject(kind,x,z,ex,ez)
    local before=t.cash
    local ok,why=works.start(t,kind,x,z,ex,ez)
    assert(not ok and type(why)=="string" and #why>0 and before==t.cash)
end
local function start(kind,x,z,ex,ez)
    local before=t.cash
    assert(works.start(t,kind,x,z,ex,ez))
    assert(t.cash==before-works.cost)
end
local function finish()
    for _=1,works.seconds*2 do works.tick() end
end
local function gradients()
    for x=384,640,8 do
        for z=384,640,8 do
            local h=get(x,z)
            assert(math.abs(h-get(x+8,z))<3.76 and math.abs(h-get(x,z+8))<3.76)
        end
    end
end

units={{team=1,def=1,x=512,z=512},{team=0,def=2,x=512,z=512}}
reject("raise",512,512) -- hostile ground unit and friendly aircraft
units[3]={team=0,def=1,x=968,z=512}
reject("raise",512,512)
units[3].x=960
reject("invalid",512,512)
reject("level",512,512) -- flat brush
reject("raise",512,0/0)
reject("raise",math.huge,512)
reject("lower",nil,512)
reject("lower",512,900)
reject("lower",96,512)
t.cash=works.cost-1
reject("raise",512,512)
t.cash=1000
assert(next(map)==nil)

start("raise",513,512)
reject("lower",648,512)
start("lower",1024,512)
assert(get(512,512)==40)
for i=1,8 do
    works.tick()
    assert(get(512,512)==40+i*4 and get(1024,512)==40-i*4)
    assert(get(640,512)==40 and get(576,512)>40 and get(576,512)<get(512,512))
    gradients()
end
start("raise",512,512)
start("lower",1024,512)
finish()
gradients()
assert(get(512,512)<=104 and get(1024,512)==2)
works.reset()
for _,h in pairs(map) do assert(h==40) end

-- Flatten a slope and restore its exact pre-order heights on restart.
units[3].x=512
for x=384,640,8 do
    for z=384,640,8 do map[key(x,z)]=40+(x-512)/8 end
end
start("level",512,512)
finish()
assert(get(488,512)==40 and get(536,512)==40)
assert(get(640,512)==56 and get(384,512)==24)
start("raise",512,512)
works.tick()
works.reset()
finish()
for x=384,640,8 do assert(get(x,512)==40+(x-512)/8) end

-- The arm's reach can originate from a building. Protect all foundations,
-- including a neutral relay and a new hostile site built during the job.
map={}
units={{team=0,def=3,x=144,z=512},{team=2,def=4,x=600,z=512}}
reject("raise",144,512)
reject("raise",600,512)
start("raise",512,512)
works.tick()
assert(get(512,512)>40 and get(568,512)==40)
local fixed=get(512,512)
units[3]={team=1,def=3,x=448,z=448}
finish()
assert(get(512,512)==fixed and get(568,512)==40)
gradients()
works.reset()
assert(get(512,512)==40)
-- Ramp interpolation is symmetric when dragged downhill. A shallow ridge
-- on the diagonal must be cut to the straight grade between the endpoints.
map={}
units={{team=0,def=1,x=700,z=700}}
reject("ramp",512,512)
reject("ramp",512,512,512,512)
reject("ramp",512,512,600,512)
reject("ramp",512,512,1032,512)
reject("ramp",512,512,512,0/0)
reject("ramp",512,512,768,768) -- already flat
for x=384,896,8 do
    for z=384,896,8 do
        local hill=math.max(0,8-math.sqrt((x-640)^2+(z-640)^2)/8)
        map[key(x,z)]=40+(x-512)/16+(z-512)/16+hill
    end
end
units[2]={team=1,def=3,x=640,z=640}
reject("ramp",768,768,512,512)
units[2]=nil
start("ramp",768,768,512,512)
local job=works.jobs()[1]
assert(job.kind=="ramp" and job.x==768 and job.ez==512 and job.team==0)
assert(job.remaining==8 and #works.jobs()==1)
reject("lower",400,512) -- too close to the far end
reject("ramp",512,768,768,512) -- crossing
works.tick()
assert(job.remaining==7 and get(640,640)==63)
finish()
assert(#works.jobs()==0 and get(640,640)==56)
assert(get(512,512)==40 and get(768,768)==72)
works.reset()
assert(get(640,640)==64)

-- Keep range anchored to the drag origin even if a friendly unit is visible
-- at the far end. Adjacent maximum-length ramps may cross at the midpoint.
units[1].x,units[1].z=1024,512
reject("ramp",512,512,1024,512)
units[1].x,units[1].z=768,512
start("ramp",512,512,1024,512)
reject("ramp",768,256,768,768)
works.reset()
assert(#works.jobs()==0)
print("Earthworks validation, cost, slope, falloff, protection, ramps, timing and reset passed")
