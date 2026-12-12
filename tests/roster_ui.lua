-- Run from games/CalderaCommand.sdd. Drive real UI callbacks with stubbed engine and GL services.
local function noop() end
local function stub(extra) return setmetatable(extra or {},{__index=function() return noop end}) end
local width,height=1280,800
local draws,images,lastMessage,state
local mx,my=100,100
local scale,W,H
local function resize(w,h)
  width,height=w,h
  scale=math.min(w/1360,h/810)
  W,H=w/scale,h/scale
  if ViewResize then ViewResize(w,h) end
end
resize(width,height)
local rules={layoutVersion=1,started=0,cash0=5000,count0=500,count1=500,winner=-1}
Game={mapSizeX=12288,mapSizeZ=12288,mapName="Copper Divide"}
local cfg=dofile("config.lua")
local ids={}
UnitDefs={}
for k,name in ipairs(cfg.units) do
  UnitDefs[k]={name=name,id=k,health=100,maxWeaponRange=50,canFly=cfg.roster[name].air,canMove=true}
  ids[k]=k
end
assert(#ids==22)
local function pos(id) local v=cfg.roster[cfg.units[id]].view return v[1],v[3],v[2] end
Spring=stub({
  GetModOptions=function() return {} end,GetGameFrame=function() return 1 end,
  GetCameraPosition=function() return 250,5000,250 end,
  GetGroundHeight=function() return 0 end,GetCameraFOV=function() return 45 end,
  GetGameRulesParam=function(k) return rules[k] end,GetMouseState=function() return mx,my end,
  SetCameraState=function(t) state=t end,
  GetTeamUnitsByDefs=function(side,id) assert(id) return {id} end,
  GetTeamUnits=function(team) return ids end,GetVisibleUnits=function() return ids end,
  GetUnitViewPosition=pos,GetUnitPosition=pos,
  GetUnitDefID=function(i) return i end,GetUnitTeam=function(i) return 0 end,
  GetUnitHealth=function() return 100,100 end,
  WorldToScreenCoords=function(x,y,z) return width*.5+(z-6144)*.4,height*.5+(x-1920)*.4,.7 end,
  SendLuaRulesMsg=function(cmd) lastMessage=cmd end,
})
VFS={Include=function(path)
    if path=='config.lua' or path=='LuaUI/strategic.lua' then return dofile(path) end
    if path=='LuaRules/earthworks.lua' or path=='LuaUI/earth_preview.lua' then return dofile(path) end
    if path=='LuaUI/wakes.lua' or path=='LuaUI/energy.lua' then return noop end
    return stub()
end}
local fonts=stub({
 GetTextWidth=function(_,str) return #str*.46 end,
 Print=function(_,str,x,y,size,align) assert(size>0 and size<200); table.insert(draws,{str=str,x=x,y=y,size=size}) end,
})
GL={QUADS=1,LINE_LOOP=2,TRIANGLE_FAN=3,LINES=4}
gl=stub({
 GetAtmosphere=function() return .2 end,LoadFont=function() return fonts end,
 GetViewSizes=function() return width,height end,BeginEnd=function(mode,f,...) return f(...) end,
 Texture=function(path) if path then images[#images+1]=path end end,
 Rect=function(a,b,c,d) assert(a and b and c and d) end,
})
dofile('LuaUI/main.lua')
local function draw()
  Update(.03)
  draws,images={},{}
  DrawScreen()
end
local function find(str,pred)
  for _,a in ipairs(draws) do if str==a.str and (not pred or pred(a)) then return a end end
  error(str..' missing')
end
local function click(x,y,button)
  mx,my=x*scale,y*scale
  draw()
  assert(MousePress(mx,my,button or 1))
  MouseRelease(mx,my,button or 1)
  draw()
end
local function key(code,shift) assert(KeyPress(code,{shift=shift},false)) draw() end
draw()
assert(#images==22)
for i,u in ipairs(cfg.units) do
  local slot=(i-1)%12+1
  key(slot<=10 and 48+slot%10 or slot==11 and 45 or 61,i>12)
  find(u:upper())
  assert(math.abs(state.px-cfg.roster[u].view[1])<cfg.roster[u].view[4])
end
local sx=W*.73-309
for i,u in ipairs(cfg.units) do
  click(sx+34+(i-1)%12*50,i<=12 and 105 or 55)
  find(u:upper())
end
click(sx+584,55) find('WISP')
click(sx+534,55) find('OSPREY')
key(275) find('WISP')
key(276) find('OSPREY')
key(103) find("22 classes     /     Live field view")
assert(state.dist>1000 and state.dist<2000)
key(103)
print("All 22 hotkeys and portraits, both sets of previous and next controls, scale view passed")
key(13)
assert(lastMessage=="start 2 corps frontier")
rules.started,rules.frontier,rules.layoutVersion=1,1,2
draw()
for _,v in ipairs({{1280,800},{1920,1080},{1280,1024},{960,720},{2560,1080},{1024,600}}) do
 resize(v[1],v[2])
 draw()
 local x=248+(W-275)*.47+10
 local w=W-x-18
 for _,u in ipairs(cfg.units) do
  local row=find(u:upper(),function(a) return a.x<W/3 and a.y>275 end)
  assert(row.y<H-142, 'HUD overlaps '..u)
  click(row.x,row.y)
  find('1  '..u:upper()..'    /    '..cfg.roster[u].role:upper())
 end
 key(120)
 key(98,true) find("OSPREY",function(a) return a.y==45 end)
 key(98) find("WISP",function(a) return a.y==45 end)
 for page,tab in ipairs(cfg.pages) do
  local label=find(tab:upper(),function(a) return a.y==205 end)
  click(label.x,label.y)
  local first=(page-1)*4
  local length=math.min(4,#cfg.units-first)
  for j=1,length do
   local u=cfg.units[first+j]
   find(u:upper(),function(a) return a.y==45 end)
   click(x+14+(j-.5)*(w-22)/length,98)
   assert(lastMessage=="production 0 train "..u,lastMessage)
   click(x+14+(j-.5)*(w-22)/length,98,3)
   find('1  '..u:upper()..'    /    '..cfg.roster[u].role:upper())
   key(120)
  end
 end
 key(98)
 print(v[1].." x "..v[2].." passed class keys, all production tabs, queue and right-click class selection")
end

-- Preview with the real earthworks planner and submit with UI callbacks.
resize(1280,800)
local shift,groundX,samples,vertices=false,2241,0,0
Spring.GetModKeyState=function() return false,false,false,shift end
Spring.GetGroundHeight=function(x,z) return 120+12*math.sin(x/90) end
Spring.TraceScreenRay=function() return "ground",{groundX,120,6144} end
Spring.GetUnitsInCylinder=function() samples=samples+1 return {1} end
gl.Vertex=function(_,_,z) if z then vertices=vertices+1 end end
local function preview(x)
  groundX=x
  mx,my=width*.5,height*.5
  vertices=0
  DrawWorld()
  draw()
end
local function tool(name)
  local label=find(name,function(a) return a.y==255 end)
  click(label.x,label.y)
end
draw()
lastMessage=nil
tool("RAISE")
preview(2241)
assert(vertices>100 and not lastMessage)
local calls=samples
preview(2242)
assert(samples==calls,"recomputed the same snapped terrain preview")
shift=true
click(W/2,H/2)
assert(lastMessage=="terrain raise 2240 6144 2240 6144")
lastMessage=nil
preview(2336)
click(W/2,H/2)
assert(lastMessage=="terrain raise 2336 6144 2336 6144")
shift=false
key(27)
lastMessage=nil
preview(2240)
assert(vertices==0)
tool("RAMP")
preview(2240)
MousePress(mx,my,1)
preview(2264)
MouseRelease(mx,my,1)
assert(not lastMessage,"short ramp was submitted")
preview(2240)
MousePress(mx,my,1)
preview(2472)
assert(vertices>100)
MouseRelease(mx,my,1)
assert(lastMessage=="terrain ramp 2240 6144 2472 6144")
lastMessage=nil
tool("LOWER")
preview(4000)
assert(vertices==0)
click(W/2,H/2)
assert(not lastMessage,"order outside supply reach was submitted")
preview(2240)
assert(vertices>100)
click(W/2,H/2,3)
preview(2240)
assert(vertices==0 and not lastMessage)
tool("LEVEL")
preview(2240)
assert(vertices>100)
MousePress(mx,my,1)
MouseRelease(mx,120,1)
assert(not lastMessage,"terrain order released on controls was submitted")
print("Terrain wireframes, grid caching, support, ramp drag, cancellation and repeated orders passed")
