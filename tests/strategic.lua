local path="games/CalderaCommand.sdd/"
local cfg=dofile(path.."config.lua")
local strategic=dofile(path.."LuaUI/strategic.lua")
local lens=strategic.lens
local function close(a,b)
    assert(math.abs(a-b)<1e-6,a.." vs "..b)
end

-- The Recoil controller caps distance at 1.333 map widths. Fit the entire
-- field in the usable area of both a standard and a tall window.
for _,size in ipairs({6144,12288}) do
    local limit=size*1.333
    for _,h in ipairs({810,1020,1360}) do
        for _,clean in ipairs({false,true}) do
            local fov,bias,span=lens(limit,limit,h,clean)
            assert(fov>=45 and fov<80)
            local top=h*(.5+(size/2+bias)/span)
            local bottom=h*(.5-(size/2-bias)/span)
            assert(top<=h-(clean and 0 or 85) and bottom>=(clean and 0 or 274))
            local prev=0
            for i=1,200 do
                local angle,offset,width=lens(limit*i/200,limit,h,clean)
                assert(width>prev,"zoom reversed")
                prev=width
                if i<100 then close(angle,45) close(offset,0) end
            end
            for _,direction in ipairs({0,.7,-1.2}) do
                local x,z=size/2,size/2
                local px,pz=x-700,z+930
                local a,b=strategic.anchor(x,z,px,pz,direction,limit,limit*.81,limit,h,clean)
                local c,d=strategic.anchor(a,b,px,pz,direction,limit*.81,limit,limit,h,clean)
                close(c,x) close(d,z)
                local oldX,oldZ=strategic.anchor(x,z,px,pz,direction,54,54,limit,h,clean)
                close(oldX,x) close(oldZ,z)
            end
        end
    end
end

strategic.reset()
strategic.add(0,"mite",42,101,100,true,.98)
strategic.add(0,"mite",43,103,104,false,.2)
strategic.add(1,"mite",45,101,100,false,.99)
strategic.add(0,"titan",44,101,100,false,1)
local chips=strategic.layout()
assert(#chips==3 and #chips[1].ids==2)
assert(chips[1].selected and chips[1].health==.2)
assert(strategic.pick(102,102,0)==chips[1])
assert(not strategic.pick(102,102,1))
assert(#strategic.class(0,"mite")==2 and #strategic.class(1,"mite")==1)
for _,c in ipairs(chips) do
    assert(strategic.pick(c.x,c.y)==c)
end

strategic.reset()
assert(not strategic.class(0,"mite"))
strategic.reserve(400,400,46,14)
strategic.add(1,"arc",34,400,400,false,1)
local byFactory=strategic.layout()[1]
assert(math.abs(byFactory.x-400)>60 or math.abs(byFactory.y-400)>24,
       "contact covers the factory controls")

-- Every unit is accounted for, even in a dense overlapping cloud. The chip
-- population is bounded by screen area, independent of the world map size.
strategic.reset()
local counts,seen={[0]=0,[1]=0},{}
for i=1,2048 do
    strategic.add(i%2,cfg.units[1+i%#cfg.units],i,750+i%113,380+(i*11)%79,false,.8)
end
chips=strategic.layout()
for _,chip in ipairs(chips) do
    for _,id in ipairs(chip.ids) do
        assert(not seen[id] and id%2==chip.team)
        counts[chip.team]=counts[chip.team]+1
        seen[id]=true
    end
end
assert(counts[0]==1024 and counts[1]==1024)
assert(#chips<70,"overcrowded icons: "..#chips)
local calls,vertices=0,0
GL={LINES=1,QUADS=2}
gl={Color=function() end,Vertex=function() vertices=vertices+1 end,
    BeginEnd=function(_,draw) calls=calls+1 draw() end}
strategic.draw({[0]={0,1,1},[1]={1,0,0}},{0,0,0},{1,1,1},function() end)
assert(calls==2 and vertices>0)
strategic.reset()
assert(not strategic.pick(102,102,0))
print("Strategic zoom, pointer anchoring, 2,048-unit stack grouping and picking passed")
