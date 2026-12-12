if tostring(Spring.GetModOptions().autotest)=="1" then VFS.Include("LuaUI/test.lua") return end

local S = Spring
local optics=VFS.Include("LuaUI/optics.lua")
-- Recoil exposes UnitDefs directly to our standalone LuaUI. The usual
-- widget handler builds this reverse lookup for widget-based games.
UnitDefNames={}
for _,def in pairs(UnitDefs) do UnitDefNames[def.name]=def end
local drive=VFS.Include("LuaUI/drive.lua")
local wakes=VFS.Include("LuaUI/wakes.lua")
local wreckage=VFS.Include("LuaUI/wreckage.lua")
local energy=VFS.Include("LuaUI/energy.lua")
local cfg = VFS.Include("config.lua")
local formations=VFS.Include("LuaRules/formation.lua")
local works=VFS.Include("LuaRules/earthworks.lua")
local earth=VFS.Include("LuaUI/earth_preview.lua")
local soil=VFS.Include("LuaUI/soil.lua")
local earthView,earthNote,earthUntil=nil,nil,0
local terrainTools={
  raise="Build up an embankment",
  lower="Excavate a depression",
  level="Grade the area to the center height",
  ramp="Drag between elevations to cut a ramp",
}
local F=VFS.Include("LuaRules/frontier.lua")
local relayPads,relayLimit=cfg.pads,cfg.limit
local maps={
  {"Copper Divide","copperdivide.jpg","24 × 24"},
  {"Rime Shelf","rimeshelf.jpg","24 × 24"},
  {"Needle Pass","needlepass.jpg","12 × 12"},
  {"Caldera","field.jpg","12 × 12"},
}
local mapIndex=1
for i,m in ipairs(maps) do if Game.mapName==m[1] then mapIndex=i end end
local frontier,layoutVersion=false,-1
local chooseFrontier=Game.mapSizeX>8000
local earthSerial=0
local units = cfg.units
local names,tips,fleet={},{},{}
local function unitTime(r,large) return r.seconds/(large and 2 or 1) end
for i,name in ipairs(units) do
  local r=cfg.roster[name]
  local d=UnitDefNames[name]
  local reach=name=="aegis" and cfg.shieldRadius or name=="mender" and cfg.repairRadius or d.maxWeaponRange
  names[i]=name:upper()
  fleet[i]=r.view
  tips[i]={}
  for _,large in ipairs({false,true}) do
    tips[i][large]=string.format("%s %s   /   %d HP   /   %d range   /   %gs     ·     %s",
      r.size,r.role:lower(),d.health,reach,unitTime(r,large),r.tactic)
  end
end
local page,formation=1,chooseFrontier and "corps" or "armada"
local modes = {"capture","defend","assault","retreat","stop"}
local labels = {"Secure","Guard","Strike","Recall","Hold"}
local orders = {
  "Take relays. Ranged units kite while reloading.",
  "Protect owned relays and keep a reserve at home.",
  "March together, then attack the enemy Citadel.",
  "Regroup at the Citadel to repair.",
  "Stand still and share targets. No kiting.",
}
local letters = {"A","B","C","D","E"}
local difficulties = {"CADET","STANDARD","VETERAN"}
local BG={.028,.06,.092}
local ink={.047,.093,.129}
local steel={.10,.17,.214}
local dim={.52,.66,.73}
local bright={.94,.98,1}
local cyan={.21,.88,1}
local red={1,.37,.24}
local gold={1,.72,.32}
local palette={[-1]=gold,[0]=cyan,[1]=red}
local vsx,vsy = gl.GetViewSizes()
local scale,W,H,mx,my
local function resize(x,y)
  vsx,vsy=x,y
  scale=math.min(x/1360,y/810)
  W,H=x/scale,y/scale
end
resize(vsx,vsy)
function ViewResize(x,y) resize(x,y) end
local title=gl.LoadFont("ui/Rajdhani-Bold.ttf",136,2,1)
local bold=gl.LoadFont("ui/Rajdhani-Bold.ttf",44,3,1.4)
local regular=gl.LoadFont("ui/Rajdhani-SemiBold.ttf",34,3,1.4)
local clock=0
local preview=12
local orbit=0
local overview,zoom=false,1
local function inspect(index)
  preview,orbit,zoom,overview=index,0,1,false
end
local function stepPreview(delta)
  inspect((preview-1+delta)%#units+1)
end
local function compare()
  overview,orbit,zoom=not overview,0,1
end
local playing=false
local paused=false
local music=true
local clean,slow=false,false
local help=false
local lesson=VFS.Include("LuaUI/tutorial.lua")
local lessonUI
local chosen=2
local buttons={}
local hint
local selection,selected,groups={},{},{}
local tracking
local drag
local notice,expires="",0
local flash
local winner=-1
local prior={}
local timeCheck=0
local mapX,mapZ=Game.mapSizeX,Game.mapSizeZ
local homeX,homeZ=unpack(cfg.bases[0])
-- Match Recoil's Spring camera distance cap so Tab frames the full map.
local maxZoom=math.max(mapX,mapZ)*1.333
local strategic=VFS.Include("LuaUI/strategic.lua")
local returnView
-- The unsynced material gadget queries this once before drawing the fleet.
-- Use the actual eye height so an easing camera changes detail at the same
-- moment as the markers. Hiding the HUD always restores the 3D models.
function CalderaStrategicView()
  if not playing or clean then return false end
  local x,y,z=S.GetCameraPosition()
  return y-S.GetGroundHeight(x,z)>2480
end
-- At map height the stock fog can erase almost all of a 24×24 terrain.
-- Scale its distance smoothly, retaining the map's palette at ground level.
local fogStart,fogEnd=gl.GetAtmosphere("fogStart"),gl.GetAtmosphere("fogEnd")
local fogBlend=0
local function altitudeFog(t)
  if fogBlend==t then return end
  fogBlend=t
  S.SetAtmosphere({fogStart=fogStart+(1.04-fogStart)*t,fogEnd=fogEnd+(1.36-fogEnd)*t})
end
local function openingCamera()
  -- Anchor to the Citadel. The units keep their size on a larger field.
  return {x=homeX+670,z=homeZ+182,dist=2280,angle=0,pitch=2.60}
end
local cam=openingCamera()
local function rule(key,default)
  return S.GetGameRulesParam(key) or default or 0
end
local function sound(key)
  S.PlaySoundFile("sounds/"..key..".wav",.63,"ui")
end
local function song()
  if music then S.PlaySoundStream("sounds/caldera.ogg",.36) else S.StopSoundStream() end
  timeCheck=clock+4
end
local function notify(text,sfx)
  notice,expires=text,clock+2.3
  if sfx then sound(sfx) end
end
local function timer(seconds)
  return string.format("%02d:%02d",math.floor(seconds/60),seconds%60)
end
local function send(msg)
  S.SendLuaRulesMsg(msg)
end
local function clamp(x,a,b) return math.max(a,math.min(x,b)) end
local function camera(x,z,d,pitch,angle,delay,fov,ground)
  S.SetCameraState({mode=2,px=x,py=ground or S.GetGroundHeight(x,z),pz=z,
                    rx=pitch,ry=angle,rz=0,dist=d,fov=fov or 45},delay or 0)
end
-- Fit both rows of deployment pads, including those behind the Citadel.
-- Camera distance is the most restrictive edge of the projected hulls.
-- Keep manual zoom independent so rotating never resets a close inspection.
local function scaleCamera()
  local pitch,a=2.64,-math.pi*.5+orbit
  local sa,ca=math.sin(a),math.cos(a)
  local sp,cp=math.sin(pitch),math.cos(pitch)
  local focal=H*.5/math.tan(math.rad(22.5))
  local fx,fy=focal/(W*.5-24),focal/(H*.5-90)
  local x1,x2,z1,z2=homeX,homeX,homeZ,homeZ
  for i,f in ipairs(fleet) do
    local r=cfg.roster[units[i]].radius
    x1,x2=math.min(x1,f[1]-r),math.max(x2,f[1]+r)
    z1,z2=math.min(z1,f[2]-r),math.max(z2,f[2]+r)
  end
  local x,z=(x1+x2)/2,(z1+z2)/2
  local y=S.GetGroundHeight(x,z)
  local distance=1
  for i,f in ipairs(fleet) do
    local spec=cfg.roster[units[i]]
    local dx,dz=f[1]-x,f[2]-z
    local dy=S.GetGroundHeight(f[1],f[2])+spec.height*.5-y
    local along=sa*dx-ca*dz
    local lateral=math.abs(ca*dx+sa*dz)
    local vertical=math.abs(sp*dy-cp*along)
    local depth=sp*along+cp*dy
    local radius=math.sqrt(spec.radius^2+(spec.height*.5)^2)
    distance=math.max(distance,
      fx*lateral+radius*math.sqrt(1+fx*fx)-depth,
      fy*vertical+radius*math.sqrt(1+fy*fy)-depth)
  end
  camera(x,z,distance*zoom,pitch,a)
end
local function pan(delay)
  cam.x=clamp(cam.x,30,mapX-30)
  cam.z=clamp(cam.z,30,mapZ-30)
  local pitch=cam.pitch
  if tracking then
    -- Lift the chase camera near tall structures. Restore the player's
    -- viewing angle progressively as the tracked unit leaves the pad.
    local function clear(p,inner,outer)
      local d=math.sqrt((p[1]-cam.x)^2+(p[2]-cam.z)^2)
      local t=clamp((outer-d)/(outer-inner),0,1)
      pitch=math.max(pitch,cam.pitch+(3.04-cam.pitch)*t*t*(3-2*t))
    end
    for _,p in pairs(cfg.bases) do clear(p,150,325) end
    for _,p in ipairs(cfg.nodes) do clear(p,48,150) end
  end
  local shift=0
  if tracking then
    -- Camera target is on the ground. Compensate horizontally for the
    -- projected height of tall mechs and gunships when following them.
    local x,y,z=S.GetUnitViewPosition(tracking,true)
    if x then shift=(y-S.GetGroundHeight(x,z))/math.tan(pitch-math.pi/2) end
  end
  local angle,bias=strategic.lens(cam.dist,maxZoom,H,clean)
  local rise=clamp((cam.dist-2400)/(maxZoom-2400),0,1)
  pitch=pitch+(3.10-pitch)*rise*rise*(3-2*rise)
  camera(cam.x+(shift-bias)*math.sin(cam.angle),cam.z-(shift-bias)*math.cos(cam.angle),
         cam.dist+shift/math.max(.08,math.sin(pitch)),pitch,cam.angle,delay,angle)
end
local function fullMap(delay)
  returnView=cam
  tracking=nil
  cam={x=mapX/2,z=mapZ/2,dist=maxZoom,angle=0,pitch=2.60}
  pan(delay)
end
local function focus(x,z,d)
  tracking=nil
  cam.x,cam.z,cam.dist=x,z,d or cam.dist
  pan(.28)
end
local function isMobile(id)
  local def=UnitDefs[S.GetUnitDefID(id)]
  return def and cfg.cost[def.name] and S.GetUnitTeam(id)==0
end
local function selectUnits(ids,append)
  if not append then selection,selected={},{} end
  for _,id in ipairs(ids) do
    if isMobile(id) and not selected[id] then
      selection[#selection+1],selected[id]=id,true
    end
  end
end
local function issue(msg)
  if #selection>0 then msg=msg.." "..table.concat(selection," ") end
  send(msg)
  sound("order")
end
local function order(i)
  issue(modes[i])
  notify((#selection>0 and #selection.." SELECTED" or "ALL UNITS").."    /    "..labels[i]:upper())
end
local factoryIndex,placement,buildResult=0,nil,0
local readyFactories={}
local function production(key,default)
  return rule(factoryIndex==0 and key or "line"..factoryIndex.."_"..key,default)
end
local function command(msg)
  send("production "..factoryIndex.." "..msg)
end
local function factoryReady(i)
  local id=rule("pad"..i,-1)
  return id>=0 and cfg.pads[i].kind=="factory" and S.GetUnitTeam(id)==0 and S.GetUnitRulesParam(id,"built")==1
end
local function available(i,pad)
  if frontier then
    return placement=="extractor" and pad.kind=="extractor" and rule("pad"..i,-1)<0
  end
  return placement==pad.kind and rule("pad"..i,-1)<0 and
    (pad.team==0 or (pad.node and rule("owner"..pad.node,-1)==0))
end
local function build(i)
  local pad=cfg.pads[i]
  if not available(i,pad) then return end
  if not frontier and rule("cash0")<cfg.industry[pad.kind].cost then notify("INSUFFICIENT ALLOY") return end
  send("build "..i)
  local _,_,_,shift=S.GetModKeyState()
  if not (frontier and shift) then placement=nil end
  sound("click")
end
local function choose(i)
  factoryIndex,placement=i,nil
  if i>0 then S.Echo("CALDERA factory selected",i) end
  sound("click")
end
local function train(i)
  if rule("cash0")<cfg.cost[units[i]] then notify("INSUFFICIENT ALLOY") return end
  if production("queue")>=8 then notify("QUEUE FULL") return end
  if rule("count0")+rule("queued0")>=cfg.limit then notify("FLEET AT CAPACITY") return end
  command("train "..units[i])
  sound("click")
end
local function togglePause()
  paused=not paused
  help=false
  S.SendCommands("pause "..(paused and "1" or "0"))
end
local ready=false
local function setSlow(active)
  slow=active
  S.SendCommands(active and "setspeed 0.25" or "setspeed 1")
end
local function deploy()
  if not ready or playing then return end
  send("start "..chosen.." "..formation..(chooseFrontier and " frontier" or " relays"))
  sound("deploy")
end
local function practice()
  if not ready or playing then return end
  send("tutorial")
  sound("deploy")
end
local function replay()
  if paused then togglePause() end
  send("restart")
  help=false
end
local function quit()
  if winner>=0 then send("exit") end
  S.SendCommands("quitforce")
end

function GameSetup() return true,true end
local function hideDefaultUI()
  gl.SlaveMiniMap(true)
  S.SendCommands({"tooltip 0","console 0","resbar 0","info 0","clock 0","showfps 0","speed 0"})
end
hideDefaultUI()
function GameStart()
  -- Older installs default to depth softening, which hides the particles
  -- on some GL drivers. Apply the same setting as a fresh installation.
  S.SendCommands("softparticles 0")
  S.Echo("CALDERA battlefield",Game.mapName)
  ready=true
  song()
  S.Echo("CALDERA command online")
end
if S.GetGameFrame()>0 then GameStart() end

-- Exercise the renderer without desktop input. Show the normal HUD
-- during deployment, then hide it for an unobstructed battle view.
if tostring(S.GetModOptions().rendercheck)=="1" then
  -- Prefer a nearby exchange over cutting between distant fronts. Only the
  -- automated check runs this camera. No unit or fleet orders are changed.
  local function frameBattle()
    local bx,bz,range,best
    for _,id in ipairs(S.GetTeamUnits(0)) do
      local kind,_,target=S.GetUnitWeaponTarget(id,1)
      if kind==1 then
        local x,_,z=S.GetUnitPosition(id)
        local tx,_,tz=S.GetUnitPosition(target)
        if x and tx then
          local a,b=(x+tx)/2,(z+tz)/2
          local distance=math.sqrt((tx-x)^2+(tz-z)^2)
          local score=math.sqrt((a-cam.x)^2+(b-cam.z)^2)+distance*.4
          if not best or score<best then
            bx,bz,range,best=a,b,distance,score
          end
        end
      end
    end
    if not best then return end
    cam.x,cam.z=bx,bz
    cam.pitch,cam.dist=2.34,math.max(530,range*1.28+190)
    pan(best>900 and 0 or 1.1)
  end
  function GameFrame(f)
    if f==90 then deploy() end
    if f==210 and playing then
      clean=true
      cam.x,cam.z,cam.dist=cfg.nodes[3][1],cfg.nodes[3][2],1350
      pan(2)
    end
    if playing and f>=300 and f<1800 and f%60==0 then frameBattle() end
    if f==1800 then
      if playing then S.Echo("CALDERA graphics check complete") end
      quit()
    end
  end
end

function Update(dt)
  local cx,cy,cz=S.GetCameraPosition()
  altitudeFog(clamp((cy-S.GetGroundHeight(cx,cz)-2400)/3900,0,1))
  dt=dt or S.GetLastUpdateSeconds()
  clock=clock+dt
  if music and clock>=timeCheck then
    local pos,total=S.GetSoundStreamTime()
    if not total or total<=0 or pos>=total then song() end
    timeCheck=clock+1
  end
  if layoutVersion~=rule("layoutVersion") then
    layoutVersion=rule("layoutVersion")
    frontier=rule("frontier")==1
    cfg.limit=frontier and cfg.frontierLimit or relayLimit
    cfg.pads=frontier and {} or relayPads
    if frontier then
      for i=1,rule("siteCount") do
        cfg.pads[i]={kind=rule("siteKind"..i),x=rule("siteX"..i),z=rule("siteZ"..i)}
      end
    end
  end
  local running=rule("started")==1
  if running~=playing then
    playing=running
    lesson.stop()
    factoryIndex,placement,buildResult=0,nil,rule("buildResult")
    readyFactories={}
    earthSerial=rule("earthSerial")
    earthView,earthUntil=nil,0
    soil.reset()
    earth.clear()
    inspect(preview)
    clean=false
    if slow then setSlow(false) end
    selectUnits({})
    drag,groups,prior,tracking,returnView=nil,{},{},nil,nil
    if playing then
      page=1
      cam=openingCamera()
      if rule("training")==1 then
        lesson.start(lessonUI)
        notify("PRACTICE    /    RIVAL INACTIVE")
      else
        if rule("count0")>=100 then fullMap(0) else pan(.7) end
        notify(frontier and "FRONTIER    /    CLAIM ORE AND DESTROY THEIR CITADEL" or
               "FLEET DEPLOYED    /    SECURING RELAYS")
      end
    end
  end
  if playing and winner<0 then
    for i,pad in ipairs(cfg.pads) do
      if pad.kind=="factory" then
        local id=factoryReady(i) and rule("pad"..i) or nil
        if id and id~=readyFactories[i] then
          notify("FACTORY ONLINE    /    SELECT IT TO MANAGE PRODUCTION","ready")
          S.Echo("CALDERA factory online",i)
        end
        readyFactories[i]=id
      end
    end
  end
  if playing and factoryIndex~=0 and not readyFactories[factoryIndex] then
    choose(0)
    notify("FACTORY LOST    /    QUEUE REFUNDED")
  end
  if playing and buildResult~=rule("buildResult") then
    buildResult=rule("buildResult")
    local pad=cfg.pads[rule("buildSite")]
    local reason=rule("buildFeedback","")
    notify(pad and pad.kind:upper().."    /    CONSTRUCTION STARTED" or
           reason~="" and reason or "BUILD FAILED    /    CHECK SITE AND ALLOY")
    S.Echo("CALDERA placement",pad and pad.kind or reason)
  end
  if playing and earthSerial~=rule("earthSerial") then
    earthSerial=rule("earthSerial")
    earth.clear()
    earthNote,earthUntil=rule("earthResult"),clock+1.4
    notify(earthNote,"click")
    S.Echo("CALDERA terrain order",rule("earthResult"))
  end
  local result=rule("winner",-1)
  if result~=winner then
    winner=result
    if winner>=0 then
      clean=false
      if slow then setSlow(false) end
      sound(winner==0 and "win" or "defeat")
    end
  end
  drive.update(dt,playing,paused or winner>=0)
  if not playing then
    if overview then
      -- Look across the real starting pads. All units share a single camera
      -- projection and use exactly the same distance meshes as in battle.
      scaleCamera()
      return
    end
    local f=fleet[preview]
    local a=f[6]+orbit+math.sin(clock*.14)*.15
    local pitch=f[5]
    local distance=f[4]*zoom+2*math.sin(clock*.21)
    local focus=f[3]
    if f[7] and not clean then
      -- Leave room for the lower portrait tray and narrow displays.
      distance=distance*math.max(1,1.51*vsy/vsx)
      focus=focus-distance*.053
    end
    local along=focus/math.tan(pitch-math.pi/2)
    local lateral=clean and 0 or distance*math.min(.30,.128*vsx/vsy)
    -- An overhang changes sides during an orbit. Keep the silhouette
    -- centered even when the player hides the deployment menu.
    lateral=lateral+(f[7] or 0)*math.sin(a)
    local x=f[1]+along*math.sin(a)-lateral*math.cos(a)
    local z=f[2]-along*math.cos(a)-lateral*math.sin(a)
    -- The lateral offset can land on a slope. Always frame the actual pad.
    camera(x,z,distance+math.sqrt(focus^2+along^2),pitch,a,nil,nil,S.GetGroundHeight(f[1],f[2]))
    return
  end
  if winner>=0 or paused then return end
  lesson.update(selection,cam,factoryIndex,placement)
  for i=1,5 do
    local owner=rule("owner"..i,-1)
    if prior[i] and prior[i]~=owner then
      if owner==0 then notify("RELAY "..letters[i].."    /    SECURED","capture")
      elseif prior[i]==0 then notify("RELAY "..letters[i].."    /    LOST","lost") end
    end
    prior[i]=owner
  end
  local function held(k) return S.GetKeyState(string.byte(k)) and 1 or 0 end
  local dx,dz=held("d")-held("a"),held("s")-held("w")
  local spin=held("e")-held("q")
  local _,ctrl=S.GetModKeyState()
  if ctrl then dx,dz=0,0 end
  if dx~=0 or dz~=0 then tracking,returnView=nil,nil end
  if tracking then
    local x,_,z=S.GetUnitViewPosition(tracking)
    if x then cam.x,cam.z=x,z else tracking=nil end
  end
  if dx~=0 or dz~=0 or spin~=0 or tracking then
    local speed=math.min(dt,.09)*cam.dist*.76
    cam.angle=cam.angle+spin*dt*1.35
    local c,s=math.cos(cam.angle),math.sin(cam.angle)
    cam.x=cam.x+(dx*c-dz*s)*speed
    cam.z=cam.z+(dz*c+dx*s)*speed
    pan()
  end
end

function UnitDestroyed(id,def,team)
  if playing and rule("started")==1 and winner<0 then
    optics.shock(id,def)
    wreckage.destroyed(id,def,team)
  end
  if tracking==id then tracking=nil end
  if selected[id] then
    selected[id]=nil
    for i,u in ipairs(selection) do if u==id then table.remove(selection,i) break end end
  end
end
function UnitCreated(id,def,team)
  if playing and team==0 and winner<0 and rule("seconds")>1 and cfg.roster[UnitDefs[def].name] then sound("ready") end
end

local function color(c,a) gl.Color(c[1],c[2],c[3],a or 1) end
local function box(x,y,w,h,c,a)
  color(c,a)
  gl.Rect(x,y,x+w,y+h)
end
local function line(x,y,x2,y2,c,a,width)
  color(c,a)
  gl.LineWidth(width or 1)
  gl.BeginEnd(GL.LINES,function() gl.Vertex(x,y) gl.Vertex(x2,y2) end)
  gl.LineWidth(1)
end
local function shape(points,c,a)
  color(c,a)
  gl.BeginEnd(GL.TRIANGLE_FAN,function()
    for i=1,#points,2 do gl.Vertex(points[i],points[i+1]) end
  end)
end
local function diamond(x,y,r,c,a)
  shape({x,y+r,x+r,y,x,y-r,x-r,y},c,a)
end
local function fade(x,y,w,h,c,first,last)
  gl.BeginEnd(GL.QUADS,function()
    color(c,first) gl.Vertex(x,y) gl.Vertex(x,y+h)
    color(c,last) gl.Vertex(x+w,y+h) gl.Vertex(x+w,y)
  end)
end
local function text(str,x,y,size,c,align,light,alpha)
  local f=size>80 and title or light and regular or bold
  f:SetTextColor(c[1],c[2],c[3],alpha or 1)
  f:Print(tostring(str),x,y,size,(align or "").."v")
end
local function image(path,x,y,w,h,a)
  gl.Color(1,1,1,a or 1)
  gl.Texture("ui/"..path)
  gl.TexRect(x,y,x+w,y+h)
  gl.Texture(false)
end
local function inside(x,y,w,h)
  return mx>=x and mx<=x+w and my>=y and my<=y+h
end
local function hit(x,y,w,h,action,desc,secondary,ore)
  buttons[#buttons+1]={x,y,w,h,action,secondary,ore}
  local hover=inside(x,y,w,h)
  if hover and desc then hint=desc end
  return hover
end
local function panel(x,y,w,h)
  box(x,y,w,h,BG,.94)
  box(x,y+h-1,w,1,dim,.55)
end
local function button(x,y,w,h,str,action,active,desc)
  local hot=hit(x,y,w,h,action,desc)
  box(x,y,w,h,active and cyan or hot and steel or ink,active and .95 or .98)
  if hot then box(x,y,w,2,bright) end
  text(str,x+w/2,y+h/2,18,active and BG or hot and bright or dim,"c")
end
lessonUI={cfg=cfg,rule=rule,sound=sound,button=button,box=box,text=text,hit=hit,panel=panel,
  gold=gold,cyan=cyan,steel=steel,bright=bright,dim=dim,leave=replay,
  center=function(x,z,d)
    cam.angle,cam.pitch=0,2.69
    focus(x,z,d)
  end}
local function logo(x,y,s)
  local function wing(points,c)
    local p={}
    for i=1,#points,2 do p[i]=x+s*points[i] p[i+1]=y+s*points[i+1] end
    shape(p,c)
  end
  wing({0,1,.31,1,.61,.45,.46,.18},cyan)
  wing({.47,1,.76,1,.84,.85,.69,.58},bright)
  wing({1,1,1.3,1,.75,0,.46,0},bright)
end

local function underCursor()
  local kind,id=S.TraceScreenRay(mx*scale,my*scale)
  if kind~="unit" then return end
  local def=UnitDefs[S.GetUnitDefID(id)]
  if not def then return end
  for i,name in ipairs(units) do if name==def.name then return i end end
end
local function scaleLabels(hovered)
  local labels,occupied={},{}
  local function free(x,y,w,h)
    if x-w<9 or x+w>W-9 or y-h<75 or y+h>H-91 then return false end
    for _,r in ipairs(occupied) do
      if math.abs(x-r[1])<w+r[3] and math.abs(y-r[2])<h+r[4] then return false end
    end
    return true
  end
  local cx,cy,cz=S.GetCameraPosition()
  local focal=H*.5/math.tan(math.rad(S.GetCameraFOV()*.5))
  for i,name in ipairs(units) do
    local id=S.GetTeamUnitsByDefs(0,UnitDefNames[name].id)[1]
    if id then
      local x,y,z=S.GetUnitViewPosition(id,true)
      local px,py,depth=S.WorldToScreenCoords(x,y,z)
      if depth>0 and depth<1 then
        local dist=math.sqrt((x-cx)^2+(y-cy)^2+(z-cz)^2)
        local radius=cfg.roster[name].radius*focal/math.max(1,dist)
        labels[i]={px/scale,py/scale,radius}
        occupied[#occupied+1]={px/scale,py/scale,radius,radius}
      end
    end
  end
  -- Keep labels clear of nearby hulls even while orbiting. Hide crowded
  -- labels first. Every visible unit remains directly selectable.
  for i,label in pairs(labels) do
    local x,y,r=unpack(label)
    local w=bold:GetTextWidth(names[i])*7.5+11
    for _,side in ipairs({-1,1}) do
      local py=y+side*(r+18)
      if free(x,py,w,12) then
        occupied[#occupied+1]={x,py,w,12}
        local hot=hit(x-w,py-11,w*2,22,function() inspect(i) end)
        local on=hot or hovered==i
        box(x-w,py-11,w*2,22,on and cyan or BG,.91)
        text(names[i],x,py,15,on and BG or bright,"c")
        break
      end
    end
  end
end
local function opening()
  if overview then
    panel(24,H-86,310,62)
    text("DEPLOYMENT    /    UNIT SCALE",40,H-44,20,bright)
    text(#units.." classes     /     Live field view",40,H-67,16,cyan)
    button(W-186,H-70,162,46,"BACK     /     G",compare)
    local i=underCursor()
    scaleLabels(i)
    local label=i and (names[i].."    /    "..cfg.roster[units[i]].size:upper().."    /    CLICK TO INSPECT")
                  or "CLICK A UNIT TO INSPECT     /     DRAG TO ROTATE     /     WHEEL TO ZOOM     /     V  HIDE UI"
    local w=bold:GetTextWidth(label)*17+44
    panel((W-w)/2,24,w,42)
    text(label,W/2,45,17,i and cyan or bright,"c")
    return
  end
  fade(0,0,W*.72,H,BG,.99,0)
  fade(0,0,W*.45,H,BG,.53,0)
  local x=W*.064
  local y=H*.5
  logo(x,H-86,37)
  text("T H E A T E R    O P E R A T I O N S",x+67,H-68,16,bright)
  for i,label in ipairs({"FRONTIER","RELAY WAR"}) do
    button(x+(i-1)*204,y+177,198,36,label,function()
      chooseFrontier=i==1
      formation=chooseFrontier and "corps" or "armada"
      sound("click")
    end,chooseFrontier==(i==1))
  end
  text("CALDERA",x-4,y+122,115,bright)
  text("C  O  M  M  A  N  D",x+2,y+62,38,bright)
  local switch=hit(x,y+2,402,37,function()
    if not ready then return end
    local nextMap=maps[mapIndex%#maps+1][1]
    local script=VFS.LoadFile("LuaUI/skirmish.txt")
    ready=false
    S.Reload((script:gsub("MapName=[^;]+;","MapName="..nextMap..";")))
  end)
  box(x,y+3,402,35,switch and steel or ink)
  text(maps[mapIndex][1]:upper().."    /    "..maps[mapIndex][3],x+12,y+21,18,gold)
  text("CHANGE MAP   >",x+388,y+21,16,switch and bright or dim,"r")
  text(chooseFrontier and "Mine alloy. Place factories. Expand." or "Hold three relays to score. Reach 480 points",x,y-26,23,bright,nil,true)
  text(chooseFrontier and "Destroy their Citadel. Up to 600 per side." or "or destroy the enemy Citadel.",x,y-54,23,bright,nil,true)
  local sizes=chooseFrontier and {#units,120,500} or {10,#units,42}
  for i,option in ipairs(chooseFrontier and {"armada","corps","army"} or {"patrol","armada","legion"}) do
    local label=option:upper().."   /   "..sizes[i]
    button(x+(i-1)*136,y-105,130,34,label,function() formation=option sound("click") end,formation==option)
  end
  text("RIVAL DIFFICULTY",x,y-126,15,dim)
  for i,v in ipairs(difficulties) do
    button(x+(i-1)*136,y-177,130,35,v,function() chosen=i sound("click") end,chosen==i)
  end
  local hot=hit(x,y-263,402,64,deploy)
  box(x,y-263,402,64,hot and bright or gold)
  text(ready and "DEPLOY FLEET" or "SYNCHRONIZING",x+21,y-231,30,BG)
  text("ENTER    /    >>",x+380,y-231,17,BG,"r")
  local learn=hit(x,y-314,402,42,practice)
  box(x,y-314,402,42,learn and cyan or steel)
  box(x,y-314,4,42,cyan)
  text("PLAY TUTORIAL",x+20,y-293,22,learn and BG or cyan)
  text("GUIDED PRACTICE    /    J",x+384,y-293,16,learn and BG or bright,"r")
  button(x,43,135,38,"FIELD GUIDE",function() help=true end)
  button(x+144,43,110,38,"QUIT",quit)
  button(x+263,43,139,38,"UNIT SCALE   G",compare)
  local sx=W*.73-309
  local r=cfg.roster[units[preview]]
  panel(sx,24,618,169)
  text(names[preview],sx+13,170,23,bright)
  text((r.size.."   /   "..r.role):upper(),sx+124,170,17,cyan)
  text(string.format("%02d    /    %02d",preview,#units),sx+603,170,17,dim,"r")
  text(r.tactic,sx+13,146,math.min(17,444/regular:GetTextWidth(r.tactic)),bright,nil,true)
  text(cfg.cost[units[preview]].." ALLOY    /    "..unitTime(r,chooseFrontier).."s",sx+603,146,16,dim,"r")
  -- The upper row follows the original 1 through = shortcuts. Shift with
  -- the same number row selects machines on the lower row.
  local hover
  for i,u in ipairs(units) do
    local slot=(i-1)%12+1
    local a,b=sx+10+(slot-1)*50,i<=12 and 82 or 32
    local hot=hit(a,b,48,47,function() inspect(i) sound("click") end)
    box(a,b,48,47,(hot or preview==i) and steel or ink)
    image(u..".png",a+1,b+1,46,46)
    if preview==i then box(a,b,48,3,cyan) end
    if hot then
      local key=slot<=10 and tostring(slot%10) or slot==11 and "-" or "="
      hover=names[i].."    /    "..(i>12 and "SHIFT + " or "")..key
    end
  end
  for delta=-1,1,2 do
    local a=sx+535+delta*25
    local hot=hit(a,32,48,47,function() stepPreview(delta) sound("click") end)
    box(a,32,48,47,hot and steel or ink)
    for side=-1,1,2 do
      line(a+24-delta*4,55+side*8,a+24+delta*4,55,hot and bright or cyan,1,2)
    end
    if hot then hover=delta<0 and "PREVIOUS    /    LEFT ARROW" or "NEXT    /    RIGHT ARROW" end
  end
  if hover then
    local width=bold:GetTextWidth(hover)*16+24
    local left=clamp(mx-width/2,sx,sx+618-width)
    box(left,198,width,30,BG,.95)
    text(hover,left+width/2,213,16,cyan,"c")
  end
end

local function guide()
  box(0,0,W,H,BG,.79)
  local x,y=W/2-350,H/2-295
  panel(x,y,700,590)
  box(x,y+586,182,4,cyan)
  text("FIELD GUIDE",x+34,y+534,39,bright)
  local large=playing and frontier or not playing and chooseFrontier
  local rows={
    {"VICTORY","Hold 3 / 4 / 5 relays for 1 / 2 / 3 points per second."},
    {"PRIORITY","Right-click a top relay badge to reinforce that sector."},
    {"ALLOY","Earn 7/s plus 2 per relay and 6 per powered extractor."},
    {"BUILD","Choose a structure, then a pad at home or a held relay."},
    {"POWER","Add generators to prevent slowdowns on a full grid."},
    {"FACTORIES","Click a factory to manage its queue, plan and rally."},
    {"TERRAIN","Click near allies to dig or raise land. Drag to ramp."},
    {"B   /   SHIFT + B","Cycle build tabs. Right-click a card to select its class."},
    {"1  2  3  4  5","Secure territory, guard, strike, recall or hold position."},
    {"AUTONOMY","Orders affect the whole fleet unless you select a squad."},
    {"REPAIRS","Damaged units fall back below 28% and return at 95%."},
    {"LEFT DRAG","Select a squad. Shift adds units. Click ground to clear."},
    {"RIGHT DRAG","Draw a front. Short lines fold into ranks."},
    {"RIGHT CLICK","Move together or focus fire on one enemy."},
    {"CTRL + 6 TO 9","Save a group. Press its number to recall it."},
    {"WASD   /   Q E","Pan or rotate. Drag middle to tilt. Scroll to zoom."},
    {"F   /   SPACE   /   TAB","Follow a unit, return to base or see the whole map."},
    {"V   /   T","Hide the interface or toggle quarter-speed playback."},
    {"ESC   /   H","Pause or open this guide."},
  }
  if large then
    rows[1]={"FRONTIER","Destroy their Citadel. Letters mark fronts, not scores."}
    rows[2]={"EXPAND","Select Extractor. Click ore or drag a box to survey."}
    rows[3]={"ALLOY","Earn 24/s plus 12 per powered extractor."}
    rows[4]={"BUILD","Place on level land within 720 of your ground forces."}
    rows[5]={"MANAGE","Enable Auto Build for mines, grid and factories."}
    rows[9]={"1  2  3  4  5","Secure mines, guard, strike, recall or hold position."}
  end
  for i,row in ipairs(rows) do
    text(row[1],x+34,y+515-i*22,17,cyan)
    text(row[2],x+198,y+515-i*22,18,bright,nil,true)
  end
  button(x+34,y+26,632,43,"BACK",function() help=false end,true)
end

function DrawScreen()
  mx,my=S.GetMouseState()
  mx,my=mx/scale,my/scale
  hint,buttons=nil,{}
  if clean then return end
  gl.PushMatrix()
  gl.Scale(scale,scale,1)
  if not playing then opening() else battlefield() end
  if help then buttons={} guide() end
  gl.PopMatrix()
  gl.Color(1,1,1,1)
end


function DrawScreenEffects() optics.draw(vsx,vsy,not playing and not overview,fleet[preview][4]*zoom) end
function Shutdown()
  soil.reset()
  altitudeFog(0)
  optics.shutdown()
  drive.shutdown()
  S.StopSoundStream()
  gl.DeleteFont(regular)
  gl.DeleteFont(bold)
  gl.DeleteFont(title)
end

local function badge(i,x,y,r)
  local capture=rule("capture"..i)
  local c=palette[rule("owner"..i,-1)]
  diamond(x,y,r+2,BG,.92)
  diamond(x,y,r,c)
  diamond(x,y,r-2,BG)
  text(letters[i],x,y,r*1.2,c,"c")
  if math.abs(capture)>0 and math.abs(capture)<100 then
    box(x-r,y-r-6,r*2,4,BG)
    box(x-r,y-r-6,r*2*math.abs(capture)/100,4,capture<0 and red or cyan)
  end
  if rule("priority")==i then
    line(x-r,y+r+4,x+r,y+r+4,cyan,1,3)
  end
  if rule("contested"..i)==1 then
    diamond(x+r,y+r,4+math.sin(clock*7),red)
  end
end
local mapInset,mapSpan=24,206
-- A single geometry pass for both sides, irrespective of army size.
local function minimapDots(transform)
  for side=0,1 do
    local c=palette[side]
    local dots=S.GetTeamUnits(side)
    local radius=clamp(16/math.sqrt(math.max(1,#dots)),.82,1.8)
    for _,id in ipairs(dots) do
      local x,_,z=S.GetUnitPosition(id)
      if x then
        local px,py=transform(x,z)
        local r=selected[id] and math.max(1.25,radius) or radius
        color(selected[id] and bright or c)
        gl.Vertex(px-r,py-r) gl.Vertex(px+r,py-r)
        gl.Vertex(px+r,py+r) gl.Vertex(px-r,py+r)
      end
    end
  end
end
local function tacticalMap()
  local size=mapSpan
  panel(mapInset-6,mapInset-6,size+12,size+12)
  image(maps[mapIndex][2],mapInset,mapInset,size,size,.69)
  for j=1,3 do
    box(mapInset,mapInset+j*size/4,size,1,bright,.13)
    box(mapInset+j*size/4,mapInset,1,size,bright,.13)
  end
  local function transform(x,z)
    return mapInset+x*size/mapX,mapInset+(1-z/mapZ)*size
  end
  for side=0,1 do
    local c=palette[side]
    local x,y=transform(unpack(cfg.bases[side]))
    box(x-5,y-5,10,10,c)
  end
  gl.BeginEnd(GL.QUADS,minimapDots,transform)
  for i,p in ipairs(cfg.nodes) do
    local x,y=transform(unpack(p))
    badge(i,x,y,10)
  end
  for i,pad in ipairs(cfg.pads) do
    if frontier and pad.kind=="extractor" and rule("pad"..i,-1)<0 then
      local x,y=transform(pad.x,pad.z)
      local active=placement=="extractor"
      diamond(x,y,active and 4 or 2.6,BG)
      diamond(x,y,active and 3 or 1.6,rule("claim"..i)>0 and cyan or gold)
      if active then hit(x-4,y-4,8,8,function() build(i) end,"Mine or dispatch a survey",nil,true) end
    elseif available(i,pad) then
      local x,y=transform(pad.x,pad.z)
      diamond(x,y,8,BG)
      diamond(x,y,6,gold)
      hit(x-7,y-7,14,14,function() build(i) end,"Build "..pad.kind.." here")
    end
  end
  color(bright,.72)
  gl.BeginEnd(GL.LINE_LOOP,function()
    for _,p in ipairs({{0,0},{vsx-1,0},{vsx-1,vsy-1},{0,vsy-1}}) do
      local _,v=S.TraceScreenRay(p[1],p[2],true,false,true,true)
      if type(v)=="table" then gl.Vertex(transform(clamp(v[1],0,mapX),clamp(v[3],0,mapZ))) end
    end
  end)
end

local function topBar()
  local x=W/2
  panel(x-276,H-83,552,83)
  text(rule("training")==1 and "PRACTICE" or timer(rule("seconds")),x,H-21,22,bright,"c")
  for i=1,5 do
    local px=x+(i-3)*36
    badge(i,px,H-54,16)
    if i==1 then lesson.target("relay",px-15,H-73,30,35) end
    hit(px-15,H-73,30,35,function() focus(cfg.nodes[i][1],cfg.nodes[i][2],1070) end,
        (frontier and "Front " or "Relay ")..letters[i].."  /  Click to focus  /  Right-click to toggle fleet priority",
        function() send("priority "..i) sound("order") end)
  end
  for side=0,1 do
    local s=side==0 and -1 or 1
    local c=palette[side]
    local score=rule("score"..side)
    local offset=x+s*186
    text(side==0 and "VANGUARD" or "SOVEREIGN",offset,H-21,16,c,"c")
    local fraction=score/cfg.goal
    if frontier then
      local hp,maxhp=S.GetUnitHealth(rule("hq"..side))
      fraction=hp and hp/maxhp or 0
    end
    text(frontier and ("HQ   "..math.ceil(fraction*100).."%") or score.." / "..cfg.goal,offset,H-48,26,bright,"c")
    box(offset-66,H-70,132,4,steel)
    box(offset-66,H-70,132*fraction,4,c)
  end
  panel(18,H-73,282,55)
  logo(34,H-59,26)
  text(rule("cash0"),76,H-45,rule("cash0")>=1000 and 24 or 29,bright)
  text("+"..rule("income0").."/s",151,H-45,19,cyan)
  box(204,H-62,1,33,steel)
  text(rule("count0").." / "..cfg.limit,251,H-45,22,bright,"c")
  lesson.target("home",18,H-73,282,55)
  hit(18,H-73,282,55,function() focus(homeX,homeZ,970) end,"Alloy   /   Income   /   Fleet strength     ·     Focus Citadel")
  panel(18,H-106,282,32)
  local rate=rule("rate0",100)
  text("POWER   "..rule("demand0").." / "..rule("power0"),33,H-90,16,rate<100 and gold or dim)
  text(rate<100 and "OUTPUT  "..rate.."%" or "GRID ONLINE",284,H-90,16,rate<100 and gold or cyan,"r")
  hit(18,H-106,282,32,function() end,"Demand / capacity   ·   Build generators to restore extractor and factory output")
  if frontier then
    local auto=rule("assist")==1
    if rule("surveyCount")>0 then
      button(W-241,H-142,217,34,"SURVEYS   "..rule("surveyCount").."     /     CLEAR",
        function() send("survey clear") end,false,"Cancel outstanding extractor requests")
    end
    button(W-241,H-102,217,34,auto and "AUTO BUILD    /    ON" or "AUTO BUILD    /    OFF",
      function() send("assist") end,auto,"Delegate mines, generators and factory placement. Your orders always take priority.")
  end
  button(W-241,H-62,103,44,"GUIDE   H",function() togglePause() help=true end)
  button(W-132,H-62,114,44,"PAUSE   II",togglePause)
end

local function structures(x,w)
  local span=(w+6)/3
  for n,kind in ipairs({"extractor","generator","factory"}) do
    local spec=cfg.industry[kind]
    local px=x+(n-1)*span
    local effect=spec.yield and "+"..(spec.yield*(frontier and 2 or 1)).." alloy/s" or kind=="factory" and "New production queue" or "+"..(-spec.power).." grid capacity"
    local desc=effect..(spec.power>0 and "   /   Uses "..spec.power.." power" or "").."   /   "..spec.seconds.."s   ·   Click to show sites"
    if frontier then
      desc=effect.."   /   "..(kind=="extractor" and "Click ore to mine or send a survey" or "Place near ground forces")
    end
    local hot=hit(px,171,span-6,60,function()
      if placement==kind then placement=nil return end
      if not (frontier and kind=="extractor") and rule("cash0")<spec.cost then notify("NEED "..spec.cost.." ALLOY") return end
      placement=kind
      if frontier then sound("click") return end
      for i,pad in ipairs(cfg.pads) do
        if available(i,pad) then sound("click") return end
      end
      placement=nil
      notify(kind=="generator" and "ALL GENERATORS BUILT" or "HOLD ANOTHER RELAY TO EXPAND")
    end,desc)
    lesson.target(kind,px,171,span-6,60)
    panel(px,171,span-6,60)
    if hot or placement==kind then box(px,171,span-6,60,steel) box(px,171,span-6,3,gold) end
    image(kind..".png",px+2,172,59,59)
    text(spec.label:upper(),px+62,213,16,bright)
    text(spec.cost,px+62,190,17,rule("cash0")>=spec.cost and cyan or red)
    text(spec.seconds.."s",px+span-17,190,15,dim,"r")
  end
end

local function productionBar(x,w)
  local lines,pos={0},1
  for i in ipairs(cfg.pads) do
    if readyFactories[i] then
      lines[#lines+1]=i
      if factoryIndex==i then pos=#lines end
    end
  end
  local pad=cfg.pads[factoryIndex]
  local label=frontier and pad and "FACTORY  "..(pos-1) or pad and "FACTORY  "..(pad.node and letters[pad.node] or pad.z<homeZ and "N" or "S") or "CITADEL"
  if #lines>1 then lesson.target("line",x,237,186,36) end
  panel(x,237,w,36)
  local hot=hit(x,237,186,36,function()
    if #lines==1 then notify("BUILD A FACTORY FOR MORE QUEUES") else choose(lines[pos%#lines+1]) end
  end,"Cycle production lines   /   Right-click to focus",function() focus(pad and pad.x or homeX,pad and pad.z or homeZ,760) end)
  box(x,237,186,36,hot and steel or ink)
  text(label,x+14,255,17,bright)
  text(pos.."/"..#lines.."  >",x+172,255,16,cyan,"r")
  local rate=pad and rule("rate0") or 100
  local status=production("progress")>=1 and "EXIT BLOCKED" or production("queue")==0 and "IDLE" or "BUILDING  "..math.floor(production("progress")*100).."%"
  text(status,x+199,255,15,rate<100 and gold or dim)
  local rally=production("rx")>0
  button(x+w-191,240,116,30,rally and "MOVE RALLY" or "SET RALLY",function()
    if placement=="rally" then placement=nil else placement="rally" end
  end,placement=="rally","New units move to this point before joining the fleet")
  button(x+w-70,240,66,30,"CLEAR",function() command("clear") placement=nil end,false,"Remove rally point")
end

local function controls()
  local x=248
  local w=(W-275)*.47
  panel(18,237,218,36)
  text("TERRAIN",33,255,17,bright)
  text(works.cost.." ALLOY   /   "..works.seconds.."s",220,255,16,rule("cash0")>=works.cost and cyan or red,"r")
  local span=(w+6)/4
  for i,tool in ipairs({"raise","lower","level","ramp"}) do
    button(x+(i-1)*span,237,span-6,36,tool:upper(),function()
      if placement==tool then placement=nil return end
      if rule("cash0")<works.cost then notify("NEED "..works.cost.." ALLOY") return end
      earth.clear()
      earthView,earthUntil=nil,0
      placement=tool
      sound("click")
    end,placement==tool,terrainTools[tool].."   /   "..works.cost.." alloy, "..works.seconds.."s   /   Within "..works.range.." of ground forces")
  end
  structures(x,w)
  panel(x,18,w,146)
  local label="ENTIRE FLEET"
  if selection[1] then
    local first=S.GetUnitDefID(selection[1])
    local same=true
    for _,id in ipairs(selection) do if S.GetUnitDefID(id)~=first then same=false break end end
    label=#selection.." SELECTED"
    if same and first then
      local name=UnitDefs[first].name
      label=#selection.."  "..name:upper().."    /    "..cfg.roster[name].role:upper()
    end
  end
  text(label,x+17,137,21,bright)
  local mode=rule("doctrine")
  if #selection>0 then
    mode=S.GetUnitRulesParam(selection[1],"order") or 0
    for _,id in ipairs(selection) do
      if mode~=S.GetUnitRulesParam(id,"order") then mode=-1 break end
    end
  end
  text(mode==-1 and "MIXED" or mode==0 and "DIRECT" or mode==5 and "HOLDING" or "AUTONOMOUS",x+w-16,137,16,cyan,"r")
  local step=(w-25)/5
  for i,label in ipairs(labels) do
    local bx=x+15+(i-1)*step
    local active=mode==i
    local hot=hit(bx,37,step-5,78,function() order(i) end,orders[i])
    if i==1 then lesson.target("secure",bx,37,step-5,78) end
    box(bx,37,step-5,78,hot and steel or ink)
    if active then box(bx,37,step-5,78,cyan,.14) box(bx,37,step-5,3,cyan) end
    text(i,bx+9,101,15,dim)
    local cx=bx+step*.5-2.5
    local c=active and cyan or bright
    if i==1 then
      diamond(cx,88,11,c) diamond(cx,88,7,ink) diamond(cx,88,3,c)
    elseif i==2 then
      shape({cx-10,98,cx+10,98,cx+9,86,cx,77,cx-9,86},c)
      shape({cx-7,95,cx+7,95,cx+6,87,cx,81,cx-6,87},ink)
    elseif i==3 or i==4 then
      local sign=i==3 and 1 or -1
      for j=-1,1,2 do
        line(cx-9,88+sign*(j*5-3),cx,88+sign*(j*5+4),c,1,2)
        line(cx+9,88+sign*(j*5-3),cx,88+sign*(j*5+4),c,1,2)
      end
    else box(cx-9,80,18,18,c) box(cx-6,83,12,12,ink) end
    text(label:upper(),cx,57,17,c,"c")
  end
  x=x+w+10
  w=W-x-18
  productionBar(x,w)
  panel(x,18,w,213)
  -- Allocate tab widths by label to keep longer names legible on 1280px displays.
  local tabWidths,total={},0
  for i,group in ipairs(cfg.pages) do
    tabWidths[i]=bold:GetTextWidth(group:upper())
    total=total+tabWidths[i]
  end
  local tabSize=math.min(18,(w-22-18*#cfg.pages)/total)
  local pad=(w-22-total*tabSize)/#cfg.pages
  local tx=x+14
  for i,group in ipairs(cfg.pages) do
    local span=tabWidths[i]*tabSize+pad
    if i==1 and page~=1 then lesson.target("wisp",tx,189,span-6,32) end
    local hot=hit(tx,189,span-6,32,function() page=i sound("click") end,
      "Show "..group:lower().."    /    B to cycle    /    Shift + B to go back")
    box(tx,189,span-6,32,page==i and cyan or hot and steel or ink)
    if hot then box(tx,189,span-6,2,bright) end
    text(group:upper(),tx+(span-6)/2,205,tabSize,page==i and BG or hot and bright or dim,"c")
    tx=tx+span
  end
  button(x+14,151,118,30,cfg.plans[production("plan",1)][1]:upper(),function()
        local _,ctrl=S.GetModKeyState()
        command(ctrl and "plan all" or "plan")
        if ctrl then notify("PLAN UPDATED    /    ALL PRODUCTION LINES") end
        sound("click")
      end,false,"Cycle plan   /   Ctrl-click to apply the next plan to every factory and the Citadel")
  local auto=production("auto")==1
  button(x+w-135,151,120,30,auto and "AUTO   ON" or "AUTO   OFF",function() command("auto") sound("click") end,auto,
    "Follow the selected build plan. Reserves 90 alloy.")
  for i=1,production("queue") do
    local q=production("q"..i)
    local a=x+140+(i-1)*29
    local hot=hit(a,152,27,28,function() command("cancel "..i) end,"Cancel "..names[q].."   /   Full refund")
    box(a,152,27,28,hot and red or steel)
    text(names[q]:sub(1,2),a+13,166,15,bright,"c")
    if i==1 then box(a,152,27*production("progress"),3,cyan) end
  end
  local start=(page-1)*4
  local count=math.min(4,#units-start)
  local stride=(w-22)/count
  for slot=1,count do
    local i=start+slot
    local u=units[i]
    local px=x+14+(slot-1)*stride
    local byType=S.GetTeamUnitsByDefs(0,UnitDefNames[u].id)
    local hot=hit(px,32,stride-6,109,function() train(i) end,tips[i][frontier],function()
      if #byType>0 then selectUnits(byType) sound("click") else notify("NO "..names[i].." IN THE FIELD") end
    end)
    if slot==1 then
      lesson.target("card",px,32,stride-6,109)
      if u=="wisp" then lesson.target("wisp",px,32,stride-6,109) end
    end
    box(px,32,stride-6,109,hot and steel or ink)
    local price=cfg.cost[u]
    local cx=px+(stride-6)/2
    if stride>=252 then
      local role=cfg.roster[u]
      local def=UnitDefNames[u]
      local title=role.role:upper()
      image(u..".png",px+5,54,92,92)
      text(title,px+101,121,math.min(18,(stride-119)/bold:GetTextWidth(title)),cyan)
      text(def.health.." HP",px+101,98,16,bright)
      text(unitTime(role,frontier).."s   /   BUILD",px+101,76,16,dim)
    else
      image(u..".png",cx-46,54,92,92)
    end
    if #byType>0 then
      box(px,119,22,22,BG,.82)
      text(#byType,px+11,130,16,cyan,"c")
    end
    box(px,32,stride-6,26,BG,.85)
    text(names[i],px+7,45,16,bright)
    text(price,px+stride-13,45,16,rule("cash0")>=price and cyan or red,"r")
    if hot then box(px,32,stride-6,2,cyan) end
  end
end

-- The full-map view leaves a gutter beside each flank. Its class key
-- doubles as a selector for friendly classes across all production tabs.
local function classKey(side)
  -- Two columns on wide displays. Tall windows have room for a single
  -- column and need more horizontal space for the map and its markers.
  local gutter=(W-H+410)/2
  local cols=gutter>=370 and 2 or 1
  local rows=math.ceil(#units/cols)
  local step=math.min(27,math.floor((H-508)/rows))
  local w=cols==2 and math.min(332,gutter-80) or 212
  local h=68+rows*step
  local y=(H+134-h)*.5
  local x=side==0 and 24 or W-24-w
  local c=palette[side]
  panel(x,y,w,h)
  box(x,y+h-3,w,3,c)
  text(side==0 and "VANGUARD" or "SOVEREIGN",x+14,y+h-23,21,c)
  text(rule("count"..side),x+w-14,y+h-23,21,bright,"r")
  local width=(w-14)/cols
  if cols==2 then box(x+w/2,y+29,1,h-70,steel) end
  for i,name in ipairs(units) do
    local ids=strategic.class(side,name)
    local n=ids and #ids or 0
    local left=x+7+math.floor((i-1)/rows)*width
    local cy=y+h-40-((i-1)%rows+.5)*step
    if n>0 and side==0 and not placement and hit(left,cy-step*.5,width-1,step-1,function()
      local _,_,_,shift=S.GetModKeyState()
      selectUnits(ids,shift)
      sound("click")
    end,"Select all "..names[i].." units   /   Shift to add") then
      box(left,cy-step*.5,width-1,step-1,steel)
    end
    color(n>0 and c or dim,n>0 and 1 or .46)
    gl.BeginEnd(GL.QUADS,strategic.glyph,name,left+16,cy)
    text(names[i],left+32,cy,17,n>0 and bright or dim)
    text(n,left+width-7,cy,18,n>0 and c or dim,"r")
  end
  text(side==0 and "CLICK CLASS TO SELECT" or "TAB TO RETURN",x+14,y+14,14,dim)
end

local function overhead()
  local overview=CalderaStrategicView()
  strategic.reset()
  for i,p in ipairs(cfg.nodes) do
    local x,y,z=S.WorldToScreenCoords(p[1],S.GetGroundHeight(p[1],p[2])+98,p[2])
    if z>0 and z<1 then
      local py=y/scale+(overview and 28 or 0)
      if overview then strategic.reserve(x/scale,py,16,16) end
      badge(i,x/scale,py,overview and 14 or 18)
    end
  end
  for _,id in ipairs(S.GetVisibleUnits(-1,100)) do
    local team=S.GetUnitTeam(id)
    if team==0 or team==1 then
      local x,y,z=S.GetUnitViewPosition(id)
      local hp,maxhp=S.GetUnitHealth(id)
      local hq=id==rule("hq"..team)
      local name=UnitDefs[S.GetUnitDefID(id)].name
      local building=cfg.industry[name]
      local r=cfg.roster[name] or building
      local px,py=S.WorldToScreenCoords(x,y+(r and r.height+8 or 165),z)
      px,py=px/scale,py/scale
      if overview and cfg.roster[name] then
        strategic.add(team,name,id,px,py,selected[id],hp/maxhp)
      else
        local w=hq and 86 or math.max(selected[id] and 34 or 17,r and r.radius or 23)
        local c=selected[id] and bright or palette[team]
        if hq or building or selected[id] or hp<maxhp then
          box(px-w/2-1,py-2,w+2,6,BG,.92)
          box(px-w/2,py-1,w*hp/maxhp,4,c)
        elseif cam.dist>=800 then
          box(px-6,py-1,12,3,BG,.8)
          box(px-5,py,10,2,c,.94)
        end
        if S.GetUnitIsStunned(id) then text("EMP",px,py+11,15,gold,"c")
        elseif name=="harrow" and selected[id] and S.GetUnitRulesParam(id,"braced")==1 then
          text("BRACED",px,py+11,14,cyan,"c")
        elseif S.GetUnitRulesParam(id,"repairing")==1 then text("+",px,py+11,17,gold,"c") end
        local intercept=S.GetUnitRulesParam(id,"shieldFlash")
        if intercept and S.GetGameFrame()-intercept<18 then text("DEF",px,py+11,14,c,"c") end
        if hq or building then
          local progress=S.GetUnitRulesParam(id,"built") or 1
          local label=progress<1 and math.floor(progress*100).."%" or name:upper()
          if not overview or name=="factory" or hq then
            if overview then strategic.reserve(px,py+10,46,14) end
            box(px-46,py+4,92,20,BG,.87)
            text(label,px,py+14,15,progress<1 and gold or c,"c")
            if team==0 and progress==1 and not placement and (hq or name=="factory") then
              hit(px-46,py+4,92,20,function()
                if hq then choose(0) return end
                for i in ipairs(cfg.pads) do if rule("pad"..i)==id then choose(i) return end end
              end,"Manage "..name.." production")
            end
          end
        end
      end
    end
  end
  if overview then
    strategic.layout()
    strategic.draw(palette,BG,bright,text)
    if cam.dist==maxZoom and cam.x==mapX/2 and cam.z==mapZ/2 and W-H+410>580 then
      classKey(0)
      classKey(1)
    end
    local group=strategic.pick(mx,my)
    if group and not placement then
      local label=group.mixed and "MIXED" or group.name:upper()
      hint=(group.team==0 and "SELECT" or "FOCUS").."   /   "..#group.ids.."  "..label
    end
  end
  for i,pad in ipairs(cfg.pads) do
    if available(i,pad) then
      local x,y,z=S.WorldToScreenCoords(pad.x,S.GetGroundHeight(pad.x,pad.z),pad.z)
      if z>0 and z<1 then
        x,y=x/scale,y/scale
        local size=frontier and overview and 9 or 18
        local pending=frontier and rule("claim"..i)>0
        local hot=hit(x-size,y-size,2*size,2*size,function() build(i) end,
          pending and "Cancel survey" or frontier and "Mine here or send Secure units" or
          "Build "..pad.kind.."   /   "..cfg.industry[pad.kind].cost.." alloy",nil,frontier)
        lesson.target("pad"..i,x-23,y-23,46,46)
        diamond(x,y,size+2,BG)
        diamond(x,y,size,hot and bright or pending and cyan or gold)
        text(pending and "×" or "+",x,y,size*1.4,BG,"c")
      end
    end
  end
  for i=1,rule("earthCount") do
    local pre="earth"..i
    local a,b=rule(pre.."x"),rule(pre.."z")
    local x,y,z=S.WorldToScreenCoords(a,S.GetGroundHeight(a,b)+34,b)
    if z>0 and z<1 then
      x,y=x/scale,y/scale
      local left=rule(pre.."remaining")*.5
      box(x-53,y-12,106,24,BG,.94)
      text(string.format("%s   %.1fs",rule(pre.."kind"):upper(),left),x,y+1,15,gold,"c")
      box(x-53,y-12,106*(1-left/works.seconds),3,gold)
    end
  end
  if drag and drag.b==1 and not drag.earth and not drag.map then
    local x,y=drag.x/scale,drag.y/scale
    box(x,y,mx-x,my-y,cyan,.11)
    color(cyan,.95)
    gl.BeginEnd(GL.LINE_LOOP,function()
      gl.Vertex(x,y) gl.Vertex(x,my) gl.Vertex(mx,my) gl.Vertex(mx,y)
    end)
  end
end

local function overlay()
  box(0,0,W,H,BG,.64)
  local x,y=W*.5-237,H*.5-208
  panel(x,y,474,416)
  local c=winner==1 and red or cyan
  box(x,y+412,150,4,c)
  text("C A L D E R A     /     C O M M A N D",x+34,y+367,18,c)
  text(winner<0 and "PAUSED" or winner==0 and "VICTORY" or "DEFEAT",x+32,y+309,66,bright)
  if winner>=0 then
    local why=({"Relay dominance","Citadel destroyed","Fleet withdrawn"})[rule("reason")]
    text(why.."    /    "..timer(rule("seconds")),x+34,y+250,22,c)
    text((frontier and "Frontier    " or "Score    "..rule("score0").."  -  "..rule("score1")).."      /      Eliminations    "..rule("kills0"),x+34,y+213,21,bright)
    button(x+34,y+102,406,55,"NEW SKIRMISH",replay,true)
    button(x+34,y+42,406,46,"QUIT",quit)
  else
    button(x+34,y+204,406,52,"RESUME",togglePause,true)
    button(x+34,y+148,199,45,"FIELD GUIDE",function() help=true end)
    button(x+241,y+148,199,45,music and "MUSIC   ON" or "MUSIC   OFF",function() music=not music song() end)
    if rule("training")==1 then
      button(x+34,y+92,406,45,"END LESSON",replay)
    else
      button(x+34,y+92,406,45,"WITHDRAW",function() togglePause() send("resign") end)
    end
    button(x+34,y+36,406,45,"QUIT",quit)
  end
end
function battlefield()
  if frontier then
    orders[1]="Send squads to mines. Select Extractor and click gold ore to survey."
    orders[2]="Protect mines and factories. Keep a reserve at the Citadel."
  else
    orders[1]="Take relays. Ranged units kite while reloading."
    orders[2]="Protect owned relays and keep a reserve at home."
  end
  overhead()
  tacticalMap()
  if drag and drag.survey and drag.map then
    local x,y=drag.x/scale,drag.y/scale
    box(x,y,mx-x,my-y,gold,.36)
  end
  topBar()
  controls()
  if slow then
    box(18,H-139,155,28,BG,.92)
    text("SLOW   0.25x     /     T",30,H-125,16,cyan)
  end
  if terrainTools[placement] then
    local v=earthView
    local c=v and v.error and red or cyan
    local left=W/2-310
    panel(left,H-154,620,66)
    box(left,H-154,3,66,c)
    text(placement:upper().."    /    "..works.cost.." ALLOY    /    "..works.seconds.."s",left+15,H-105,16,bright)
    text("SHIFT  REPEAT     /     RIGHT CLICK  CANCEL",left+605,H-105,15,dim,"r")
    local status=earth.status(v,works)
    if clock<earthUntil and not drag then status=earthNote end
    text(status,left+15,H-133,math.min(18,586/bold:GetTextWidth(status)),c)
  elseif placement then
    box(W/2-271,H-133,542,34,BG,.9)
    text(placement=="rally" and "CLICK TERRAIN TO SET RALLY    /    ESC CANCELS" or
      frontier and (placement=="extractor" and "CLICK GOLD ORE OR DRAG A BOX TO SURVEY" or
      placement:upper().."    /    "..(F.preview or "CHOOSE LEVEL GROUND")) or
      placement:upper().."    /    CLICK A GOLD SITE    /    ESC CANCELS",W/2,H-116,17,gold,"c")
  elseif clock<expires then
    local width=math.max(292,bold:GetTextWidth(notice)*18+40)
    box(W/2-width/2,H-133,width,34,BG,.87)
    text(notice,W/2,H-116,18,cyan,"c")
  end
  if hint and not paused and winner<0 then
    local w=regular:GetTextWidth(hint)*19+34
    local x,y=clamp(mx-w/2,12,W-w-12),my<330 and 283 or my-54
    box(x,y,w,39,BG,.96)
    text(hint,x+17,y+20,19,bright,nil,true)
  end
  if paused or winner>=0 then buttons={} overlay()
  elseif not help then lesson.draw(W,H,scale,clock,selection,factoryIndex,placement) end
end

local function fieldPoint(x,y)
  local u,v=(x/scale-mapInset)/mapSpan,(y/scale-mapInset)/mapSpan
  if not clean and u>=0 and u<=1 and v>=0 and v<=1 then
    return {u*mapX,0,(1-v)*mapZ},true
  end
  local _,p=S.TraceScreenRay(x,y,true,false,false,true)
  return p,false
end

-- Do not project or commit earthworks through control panels.
local function earthField(x,y)
  local a,b=x/scale,y/scale
  if b<=274 or b>=H-85 or (b>=H-154 and math.abs(a-W/2)<=310) then return false end
  for _,r in ipairs(buttons) do
    if a>=r[1] and a<=r[1]+r[3] and b>=r[2] and b<=r[2]+r[4] then return false end
  end
  return true
end

function MousePress(x,y,b)
  mx,my=x/scale,y/scale
  if b==3 and placement and not paused then placement,drag=nil,nil return true end
  if clean and playing and b~=2 then return true end
  for i=#buttons,1,-1 do
    local r=buttons[i]
    if inside(r[1],r[2],r[3],r[4]) then
      -- A survey may start directly on a deposit. Defer its single click until release.
      if b==1 and r[7] and placement=="extractor" then
        local _,map=fieldPoint(x,y)
        drag={survey=true,x=x,y=y,b=b,map=map,click=r[5]}
      elseif b==1 then r[5]() elseif b==3 and r[6] then r[6]() end
      return true
    end
  end
  if not playing and not help then drag={b=0,x=x,y=y} return true end
  if help or paused or winner>=0 then return true end
  local p,map=fieldPoint(x,y)
  if frontier and placement=="extractor" and b==1 and (map or my>274) then
    drag={survey=true,x=x,y=y,b=b,map=map}
    return true
  end
  if terrainTools[placement] and p and b==1 and not map and earthField(x,y) then
    drag={earth=placement,p=p,b=b}
    return true
  end
  if frontier and (placement=="factory" or placement=="generator") and p and b==1 and (map or my>274) then
    local ok,reason=F.check(0,placement,p[1],p[3],cfg.pads)
    if ok then
      send(string.format("place %s %d %d",placement,p[1],p[3]))
      local _,_,_,shift=S.GetModKeyState()
      if not shift then placement=nil end
    else
      F.preview=reason
      sound("click")
    end
    return true
  end
  if placement=="rally" and p and b==1 then
    command(string.format("rally %d %d",p[1],p[3]))
    placement=nil
    notify("RALLY POINT SET","order")
    return true
  end
  if map and b==1 then focus(p[1],p[3]) return true end
  if placement and b==1 then return true end
  if not clean and my<274 and not map then return true end
  drag={b=b,x=x,y=y,p=p,map=map}
  return true
end

function MouseMove(x,y,dx,dy,b)
  if drag and drag.b==0 then orbit=orbit+dx*.007 return end
  if drag and drag.b==2 then
    cam.angle=cam.angle-dx*.006
    cam.pitch=clamp(cam.pitch-dy*.005,1.77,3.09)
    pan()
  end
end

function MouseRelease(x,y,b)
  local d=drag
  drag=nil
  if d and d.b==0 and b==1 and overview and math.abs(d.x-x)+math.abs(d.y-y)<6 then
    local i=underCursor()
    if i then inspect(i) end
    return
  end
  if not d or d.b~=b then return end
  if d.survey then
    if placement~="extractor" or paused or winner>=0 then return end
    if d.click and math.abs(d.x-x)+math.abs(d.y-y)<6 then d.click() return end
    local ids={}
    for i,pad in ipairs(cfg.pads) do
      if available(i,pad) then
        local a,b,depth
        if d.map then
          a=(mapInset+pad.x*mapSpan/mapX)*scale
          b=(mapInset+(1-pad.z/mapZ)*mapSpan)*scale
        else
          a,b,depth=S.WorldToScreenCoords(pad.x,S.GetGroundHeight(pad.x,pad.z),pad.z)
        end
        if (not depth or depth>0 and depth<1) and (a-d.x)*(a-x)<=0 and (b-d.y)*(b-y)<=0 then
          ids[#ids+1]=i
        end
      end
    end
    if #ids>0 then
      send("survey "..table.concat(ids," "))
      notify("SURVEY    /    "..#ids.." DEPOSITS    /    ASSIGN SECURE UNITS","order")
      placement=nil
    end
    return
  end
  if d.earth then
    local p,map=fieldPoint(x,y)
    if not p or map or placement~=d.earth or paused or winner>=0 or not earthField(x,y) then return end
    local v=earth.sample(works,d.earth,d.p,p,true,rule("cash0"),clock,true)
    if v.error then
      -- Keep the tool selected so a failed ramp can be corrected in place.
      earthNote,earthUntil=earth.status(v,works),clock+1.4
      sound("click")
      return
    end
    send(string.format("terrain %s %d %d %d %d",d.earth,v.x,v.z,v.ex,v.ez))
    local _,_,_,shift=S.GetModKeyState()
    if not shift then placement=nil end
    return
  end
  local moved=math.abs(x-d.x)+math.abs(y-d.y)>9
  if b==1 then
    local ids={}
    local stack=strategic.pick(x/scale,y/scale,0)
    if moved then
      for _,id in ipairs(S.GetTeamUnits(0)) do
        local a,h,z=S.GetUnitViewPosition(id)
        local px,py=S.WorldToScreenCoords(a,h+17,z)
        if (px-d.x)*(px-x)<=0 and (py-d.y)*(py-y)<=0 then ids[#ids+1]=id end
      end
    elseif stack then
      ids=stack.ids
    else
      local kind,id=S.TraceScreenRay(x,y)
      if kind=="unit" then
        if id==rule("hq0") then choose(0) return end
        for i in ipairs(cfg.pads) do
          if id==rule("pad"..i) and factoryReady(i) then choose(i) return end
        end
        ids[1]=id
      end
    end
    local _,_,_,shift=S.GetModKeyState()
    selectUnits(ids,shift)
    if #selection>0 then sound("click") end
  elseif b==3 then
    local p=fieldPoint(x,y) or d.p
    local kind,id=S.TraceScreenRay(x,y)
    local group=strategic.pick(x/scale,y/scale,1)
    if group and not moved and not d.map then
      kind,id="unit",group.ids[1]
      p={S.GetUnitViewPosition(id)}
      if not p[1] then return end
    elseif not d.p then return end
    if moved then
      issue(string.format("line %d %d %d %d",d.p[1],d.p[3],p[1],p[3]))
    elseif not d.map and kind=="unit" and S.GetUnitTeam(id)==1 then
      issue("attack "..id)
    else
      issue(string.format("move %d %d",p[1],p[3]))
    end
    flash={p=p,time=clock}
  end
end

function MouseWheel(up)
  if not playing and not help then
    zoom=clamp(zoom*(up and .86 or 1/.86),overview and .48 or .68,overview and 1.75 or 3)
  elseif playing and not paused and winner<0 then
    local px,py=S.GetMouseState()
    local p,map=fieldPoint(px,py)
    local near=54
    if tracking then
      local r=cfg.roster[UnitDefs[S.GetUnitDefID(tracking)].name]
      near=math.max(near,r.radius*2.1)
    end
    local d=clamp(cam.dist*(up and .81 or 1/.81),near,maxZoom)
    if up and not tracking and p and not map and (clean or py>274*scale) then
      cam.x,cam.z=strategic.anchor(cam.x,cam.z,p[1],p[3],cam.angle,cam.dist,d,maxZoom,H,clean)
    elseif d==maxZoom and not tracking then
      cam.x,cam.z=mapX*.5,mapZ*.5
      cam.angle=0
    end
    cam.dist=d
    pan(.14)
  end
  return true
end

function KeyPress(key,mods,repeating)
  if key==27 and placement and not paused then placement,drag=nil,nil return true end
  if key==118 or key==104 then placement=nil end
  if key==118 and not paused and not help and winner<0 then
    if not repeating then
      clean,drag,buttons=not clean,nil,{}
      if playing and cam.dist>maxZoom*.56 then pan(.18) end
    end
    return true
  end
  if key==27 and clean then clean=false return true end
  if key==27 and overview and not help then compare() return true end
  if key==104 then clean=false end
  if key==27 or key==104 then
    if repeating then return true end
    if help then help=false
    elseif key==104 then
      if playing and not paused and winner<0 then togglePause() end
      help=true
    elseif playing and winner<0 then togglePause()
    else help=true end
    return true
  end
  if help or paused then return true end
  if not playing then
    if key==106 and not repeating then practice() return true end
    if key==103 then
      if not repeating then compare() end
      return true
    end
    local slot=key>=49 and key<=57 and key-48 or ({[48]=10,[45]=11,[61]=12})[key]
    if slot then
      if mods.shift then slot=slot+12 end
      if slot<=#units then inspect(slot) end
      return true
    end
    if key==276 or key==275 then
      stepPreview(key==276 and -1 or 1)
      return true
    end
    if key==13 and not repeating then deploy() end
    return key==13
  end
  if winner>=0 then return false end
  if key==116 then
    if not repeating then setSlow(not slow) end
    return true
  end
  if clean and key>=49 and key<=57 then return true end
  if key==98 and not repeating then
    page=(page-1+(mods.shift and -1 or 1))%#cfg.pages+1
    sound("click")
  elseif key>=49 and key<=53 then
    if not repeating then order(key-48) end
  elseif key>=54 and key<=57 then
    if mods.ctrl then
      groups[key]={unpack(selection)}
      notify("GROUP "..(key-48).."    /    "..#selection.." ASSIGNED")
    else selectUnits(groups[key] or {}) end
  elseif key==102 and not repeating then
    if tracking and (not selection[1] or tracking==selection[1]) then
      tracking=nil
      notify("FREE CAMERA")
    elseif selection[1] then
      tracking=selection[1]
      local r=cfg.roster[UnitDefs[S.GetUnitDefID(tracking)].name]
      cam.dist,cam.pitch=math.max(128,r.view[4]*1.65),2.25
      notify("FOLLOWING    /    "..UnitDefs[S.GetUnitDefID(tracking)].name:upper())
    else
      notify("SELECT A UNIT TO FOLLOW")
    end
  elseif key==32 then cam.pitch=2.60 focus(homeX,homeZ,995)
  elseif key==9 then
    if not repeating then
      if cam.dist==maxZoom and cam.x==mapX/2 and cam.z==mapZ/2 then
        cam,returnView=returnView or openingCamera(),nil
        pan(.32)
      else
        fullMap(.32)
      end
    end
  elseif key==97 and mods.ctrl then selectUnits(S.GetTeamUnits(0))
  elseif key==120 then selectUnits({})
  elseif key==97 or key==119 or key==115 or key==100 or key==113 or key==101 then
    return true
  else return false end
  return true
end

local function ring(x,z,r,c,a)
  color(c,a)
  gl.DrawGroundCircle(x,S.GetGroundHeight(x,z),z,r,64)
end
function DrawWorld()
  if playing then soil.draw(rule,works.radius) end
  drive.draw()
  wreckage.draw(playing)
  wakes(playing)
  energy(playing,fleet[preview])
  if clean or not playing or winner>=0 then return end
  gl.DepthTest(false)
  gl.LineWidth(2)
  for i,pad in ipairs(cfg.pads) do
    if frontier and pad.kind=="extractor" and rule("pad"..i,-1)<0 then
      local pending=rule("claim"..i)>0
      ring(pad.x,pad.z,pending and 85 or 46,pending and cyan or gold,placement=="extractor" and .95 or .52)
      if pending then ring(pad.x,pad.z,63,cyan,.9) end
    elseif available(i,pad) then ring(pad.x,pad.z,cfg.industry[pad.kind].radius,gold,.94) end
    if factoryIndex==i then ring(pad.x,pad.z,96,cyan,.92) end
  end
  for i=1,rule("earthCount") do
    local pre="earth"..i
    local x,z=rule(pre.."x"),rule(pre.."z")
    ring(x,z,works.radius,gold,.64)
    if rule(pre.."kind")=="ramp" then ring(rule(pre.."ex"),rule(pre.."ez"),works.radius,gold,.64) end
  end
  if frontier and (placement=="factory" or placement=="generator") then
    local p,map=fieldPoint(S.GetMouseState())
    if p and (my>274 or map) then
      local x,z=F.snap(placement,p[1],p[3])
      local ok,reason=F.check(0,placement,x,z,cfg.pads)
      F.preview=ok and "BUILD HERE    /    SHIFT TO REPEAT" or reason
      local half=cfg.industry[placement].size*8
      ring(x,z,F.reach,ok and cyan or red,.42)
      color(ok and cyan or red,.95)
      gl.BeginEnd(GL.LINE_LOOP,function()
        for _,corner in ipairs({{-1,-1},{1,-1},{1,1},{-1,1}}) do
          local a,b=x+corner[1]*half,z+corner[2]*half
          gl.Vertex(a,S.GetGroundHeight(a,b)+4,b)
        end
      end)
    end
  end
  earthView=nil
  if terrainTools[placement] and not paused and not help then
    local x,y=S.GetMouseState()
    if earthField(x,y) then
      local p,map=fieldPoint(x,y)
      if p and not map then
        local active=drag and drag.earth==placement or false
        earthView=earth.sample(works,placement,active and drag.p or p,p,active,rule("cash0"),clock)
        earth.draw(earthView,works,ring,color,cyan,gold,red)
      end
    end
  end
  if production("rx")>0 then
    local x,z=production("rx"),production("rz")
    ring(x,z,46,gold,1)
    ring(x,z,36,gold,.7)
  end
  for i,p in ipairs(cfg.nodes) do
    local c=palette[rule("owner"..i,-1)]
    ring(p[1],p[2],cfg.radius,c,.42)
  end
  local tactical=CalderaStrategicView()
  for _,id in ipairs(tactical and {} or selection) do
    local x,_,z=S.GetUnitViewPosition(id)
    if x then
      local name=UnitDefs[S.GetUnitDefID(id)].name
      ring(x,z,cfg.roster[name].radius+5,cyan,.95)
      if name=="mender" then ring(x,z,cfg.repairRadius,{.14,1,.55},.5) end
      if name=="aegis" then ring(x,z,cfg.shieldRadius,cyan,.55) end
    end
  end
  if flash and clock-flash.time<.9 then
    local t=(clock-flash.time)/.9
    ring(flash.p[1],flash.p[3],17+58*t,cyan,1-t)
  end
  if drag and drag.b==3 and drag.p then
    local x,y=S.GetMouseState()
    local p=fieldPoint(x,y)
    if p then
      -- Draw the same slots the simulation will assign, including folded
      -- ranks on a short drag and individual clearance for large units.
      local preview=drag.preview
      if not preview or x~=preview.x or y~=preview.y or clock-preview.time>.15 then
        local squad={}
        for _,id in ipairs(#selection>0 and selection or S.GetTeamUnits(0)) do
          if isMobile(id) then
            squad[#squad+1]={id=id,name=UnitDefs[S.GetUnitDefID(id)].name}
          end
        end
        local moved=math.abs(x-drag.x)+math.abs(y-drag.y)>9
        local slots=formations.assign(squad,math.floor(drag.p[1]),math.floor(drag.p[3]),
            moved and math.floor(p[1]) or nil,moved and math.floor(p[3]) or nil)
        preview={squad=squad,slots=slots,x=x,y=y,time=clock}
        drag.preview=preview
      end
      for i,slot in ipairs(preview.slots) do
        local r=cfg.roster[preview.squad[i].name].radius
        color(cyan,.87)
        gl.DrawGroundCircle(slot[1],S.GetGroundHeight(slot[1],slot[2]),slot[2],r,tactical and 10 or 32)
      end
    end
  end
  gl.LineWidth(1)
  gl.Color(1,1,1,1)
end
