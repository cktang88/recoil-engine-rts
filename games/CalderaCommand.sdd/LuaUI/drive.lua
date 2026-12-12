-- Local presentation only. Three batched quad passes share one texture.
local drive = {}
local S = Spring
local atlas = "ui/drive/particles.png"
local clouds, sparks, tracks, jets, motion = {}, {}, {}, {}, {}
local rigs, frame, time, jetCount, lastPlaying = {}, 0, 0, 0
local ground = S.GetGroundHeight
local height = {wisp=14, strider=38, bastion=36, lance=21, citadel=98,
                factory=60,generator=58,extractor=50,
                mite=8,kiln=22,needle=18,arc=11,mender=20,aegis=37,tempest=33,titan=87,
                pike=13,jackal=14,lynx=29,locust=16,anvil=25,harrow=31,
                breaker=31,warden=26,skate=14,osprey=21}
local wheelbase={lance=14.4,tempest=23,aegis=23,needle=13,pike=6.8,jackal=10.1,
                 anvil=19.6,breaker=25,warden=14.65}
local trackWidth={pike=4.2,anvil=11,breaker=14,jackal=4.8,warden=5.6,needle=5.6,tempest=9}
local maxDistance = 2700
local hidden=false
local function clamp(v) return math.max(0, math.min(1,v)) end
local function jitter() return math.random() * 2 - 1 end

local function reset()
  clouds, sparks, tracks, jets, motion = {}, {}, {}, {}, {}
  jetCount=0
end

-- These are fixed-capacity rings. A new mark replaces the oldest mark
-- even in a large formation. Storage is reused after the first loop.
local function reserve(pool, capacity, life)
  local index=(pool.cursor or 0)%capacity+1
  pool.cursor=index
  local slot=pool[index] or {}
  pool[index]=slot
  slot.start,slot.life=time,life
  return slot
end

local function puff(x,y,z,span,opacity,smoke)
  local c=reserve(clouds,360,(smoke and 2.15 or .92)*(1+.21*jitter()))
  c.x,c.y,c.z=x,y,z
  c.dx,c.dy,c.dz=5+7*jitter(),(smoke and 25 or 6)+3*jitter(),2+7*jitter()
  c.span,c.alpha,c.smoke=span,opacity,smoke
  c.angle=3.14*jitter()
end

local function damage(x,y,z,factor,amount,scale)
  puff(x,y,z,scale*21,factor*(.51+amount*.36),true)
  local e=reserve(sparks,100,.5+.24*jitter())
  e.x,e.y,e.z=x,y,z
  e.dx,e.dy,e.dz=15*jitter(),32+18*math.random(),15*jitter()
  e.size,e.alpha=scale*(2.3+amount*2.5),factor
end

local function corner(t,i,x,z)
  t[i],t[i+1],t[i+2]=x,ground(x,z)+.46,z
end

local function tread(x,z,fx,fz,opacity,offset,halfWidth)
  for s=-1,1,2 do
    local tx,tz=x+s*fz*offset,z-s*fx*offset
    local a,b,c,d=fx*6.25,fz*6.25,fz*halfWidth,-fx*halfWidth
    local t=reserve(tracks,520,8.5)
    t.alpha=.48*opacity
    corner(t,1,tx-a-c,tz-b-d)
    corner(t,4,tx-a+c,tz-b+d)
    corner(t,7,tx+a+c,tz+b+d)
    corner(t,10,tx+a-c,tz+b-d)
    puff(tx-a,t[2]+2,tz-b,17,opacity*.37)
  end
end

local function driveTracks(unit,x,z,fx,fz,opacity,offset,halfWidth)
  x,z=x-15*fx,z-15*fz
  local dx,dz=x-(unit.tx or x),z-(unit.tz or z)
  local gap=math.sqrt(dx*dx+dz*dz)
  if not unit.tx or gap>64 then
    unit.tx,unit.tz=x,z
  else
    while gap>=12 do
      unit.tx,unit.tz=unit.tx+dx*12/gap,unit.tz+dz*12/gap
      tread(unit.tx,unit.tz,fx,fz,opacity,offset,halfWidth)
      dx,dz=x-unit.tx,z-unit.tz
      gap=gap-12
    end
  end
end

-- Use animated piece positions to detect contact, not the visual frame rate.
-- A descending ankle releases a puff once per swing as it reaches the floor.
local function step(id,unit,rig,kind,opacity)
  local heavy=kind=="bastion" or kind=="titan" or kind=="harrow"
  for i=1,6 do
    local index=rig["foot"..i]
    if index then
      local x,y,z=S.GetUnitPiecePosDir(id,index)
      if x then
        local floor=ground(x,z)
        local h=y-floor
        local foot=unit[i] or {min=h,peak=h,last=-1,when=time}
        unit[i]=foot
        foot.peak=math.max(h,foot.peak)
        foot.min=math.min(h,foot.min+4*(time-foot.when))
        foot.when=time
        if foot.peak-h>1 and h<foot.min+2.6 and time-foot.last>.25 then
          puff(x,floor+2,z,heavy and 19 or kind=="mite" and 6 or 13,opacity*(heavy and .47 or .38))
          foot.last,foot.peak=time,h
        end
      end
    end
  end
end

-- Transform each Wisp nozzle through its own animated lift pod. The glow
-- follows the roll, hover and pitch even when the vehicle is stationary.
local function wisp(id,rig,x,y,z,throttle,opacity)
  local ax,ay,az,_,bx,by,bz,_,cx,cy,cz=S.GetUnitTransformMatrix(id)
  if not ax then return end
  for i=1,2 do
    local pod=rig["pod"..i]
    if pod then
      local a,b,c,_,d,e,f,_,g,h,k,_,u,v,w=S.GetUnitPieceMatrix(id,pod)
      if a then
        local s=i==1 and -.37 or .37
        u,v,w=u+s*a-.18*d-10*g,v+s*b-.18*e-10*h,w+s*c-.18*f-10*k
        jetCount=jetCount+1
        local j=jets[jetCount] or {}
        j.x,j.y,j.z=x+ax*u+bx*v+cx*w,y+ay*u+by*v+cy*w,z+az*u+bz*v+cz*w
        j.dx,j.dy,j.dz=-ax*g-bx*h-cx*k,-ay*g-by*h-cy*k,-az*g-bz*h-cz*k
        j.span=1.8+throttle*(8.5+math.sin(time*34+id))
        j.alpha=opacity*(.73+.25*throttle+.06*math.sin(time*19+id))
        jets[jetCount]=j
      end
    end
  end
end

local function sample(id,cx,cy,cz,large)
  local def=S.GetUnitDefID(id)
  if not def then return end
  local kind=UnitDefs[def].name
  if not height[kind] then return end
  local x,y,z=S.GetUnitViewPosition(id)
  if not x then return end
  local distance2=(cx-x)^2+(cy-y)^2+(cz-z)^2
  if distance2>maxDistance*maxDistance then return end
  local distance=math.sqrt(distance2)
  local opacity=clamp((maxDistance-distance)/1060)
  local unit=motion[id]
  if not unit or unit.def~=def then
    unit={def=def,nextPlume=0}
    motion[id]=unit
  end
  unit.seen=frame
  -- Spread joint and suspension probes over four ticks in a crowd.
  -- Nearby exhaust still follows its moving nozzle on every render.
  if large and distance>820 then
    if unit.nextProbe and frame<unit.nextProbe then return end
    unit.nextProbe=frame+(unit.nextProbe and 4 or 1+id%4)
  end
  if not rigs[def] then rigs[def]=S.GetUnitPieceMap(id) end
  local vx,_,vz=S.GetUnitVelocity(id)
  local speed=math.sqrt(vx*vx+vz*vz)*30
  if kind=="wisp" then
    if not large or distance<=820 then wisp(id,rigs[def],x,y,z,clamp(speed/120),opacity) end
  elseif speed>3 then
    if wheelbase[kind] then
      local fx,_,fz=S.GetUnitDirection(id)
      driveTracks(unit,x,z,fx,fz,opacity,wheelbase[kind],(trackWidth[kind] or 10.5)*.5)
    elseif rigs[def].foot1 then
      step(id,unit,rigs[def],kind,opacity)
    end
  end
  if time>=unit.nextPlume then
    local hp,max=S.GetUnitHealth(id)
    local built=S.GetUnitRulesParam(id,"built")
    local critical=hp and max>0 and hp/max<.31 and (not built or built==1)
    unit.nextPlume=time+(critical and .12 or .28)
    if built and built<1 then
      -- Welding sparks follow the rising chassis at the foundation.
      local a=math.random()*6.283
      local r=kind=="factory" and 48 or 28
      local e=reserve(sparks,100,.42+.2*math.random())
      e.x,e.y,e.z=x+math.cos(a)*r,y+5,z+math.sin(a)*r
      e.dx,e.dy,e.dz=22*jitter(),48+22*math.random(),22*jitter()
      e.size,e.alpha=3,opacity
      unit.nextPlume=time+.07
    elseif built and not critical and S.GetUnitRulesParam(id,"working")==1 then
      if kind=="factory" or kind=="generator" then
        local fan=rigs[def].fan or rigs[def].rotor
        local a,b,c=S.GetUnitPiecePosDir(id,fan)
        puff(a,b+6,c,12,opacity*.16,true)
      end
    end
    if critical then
      local fx,_,fz=S.GetUnitDirection(id)
      local scale=kind=="citadel" and 2.8 or kind=="titan" and 1.9 or kind=="mite" and .4 or kind=="wisp" and .7 or 1
      damage(x-fx*5*scale,y+height[kind],z-fz*5*scale,opacity,1-hp/(.31*max),scale)
    end
  end
end

function drive.update(_,playing,paused)
  local now=S.GetGameFrame()
  if lastPlaying~=playing or now<frame then reset() end
  lastPlaying=playing
  -- Tactical contacts have no animated meshes. Skip both the visibility
  -- query and the entire particle pass while the strategic overlay is up.
  local x,y,z=S.GetCameraPosition()
  if (CalderaStrategicView and CalderaStrategicView()) or y>maxDistance+800 then
    if not hidden then reset() end
    hidden=true
    return
  end
  hidden=false
  if paused then return end
  -- The simulation clock already accounts for pause and changes in game speed.
  time=(now+S.GetFrameTimeOffset())/30
  frame=now
  jetCount=0
  local visible=S.GetVisibleUnits(-1,60,false) or {}
  local large=#visible>128
  for _,id in ipairs(visible) do sample(id,x,y,z,large) end
  for id,state in pairs(motion) do
    if state.seen~=frame then motion[id]=nil end
  end
end

local vertex,uv=gl.Vertex,gl.TexCoord
local function drawMarks()
  for _,t in ipairs(tracks) do
    local age=(time-t.start)/t.life
    if age<1 then
      gl.Color(.11,.085,.056,t.alpha*(1-age*age))
      uv(.501,.004) vertex(t[1],t[2],t[3])
      uv(.749,.004) vertex(t[4],t[5],t[6])
      uv(.749,.996) vertex(t[7],t[8],t[9])
      uv(.501,.996) vertex(t[10],t[11],t[12])
    end
  end
end

local right,up
local function sprite(x,y,z,radius,angle,tile)
  local c,s=radius*math.cos(angle),radius*math.sin(angle)
  local a,b=c+s,c-s
  local l,r=tile*.25+.001,tile*.25+.249
  local dx,dy,dz=right[1]*b+up[1]*a,right[2]*b+up[2]*a,right[3]*b+up[3]*a
  local ux,uy,uz=right[1]*a-up[1]*b,right[2]*a-up[2]*b,right[3]*a-up[3]*b
  uv(l,.004) vertex(x-dx,y-dy,z-dz)
  uv(r,.004) vertex(x+ux,y+uy,z+uz)
  uv(r,.996) vertex(x+dx,y+dy,z+dz)
  uv(l,.996) vertex(x-ux,y-uy,z-uz)
end

local function drawPlumes()
  for _,p in ipairs(clouds) do
    local dt=time-p.start
    if dt<p.life then
      local t=dt/p.life
      local a=p.alpha*(1-t)^1.6
      if p.smoke then gl.Color(.13+.15*t,.14+.14*t,.16+.12*t,a)
      else gl.Color(.74,.65,.49,a) end
      sprite(p.x+dt*p.dx,p.y+dt*p.dy,p.z+dt*p.dz,p.span*(.38+t),
             p.angle+t*.62,p.smoke and 1 or 0)
    end
  end
end

local function drawLight()
  for _,e in ipairs(sparks) do
    local dt=time-e.start
    if dt<e.life then
      local t=dt/e.life
      gl.Color(1,.31,.045,e.alpha*(1-t*t))
      sprite(e.x+dt*e.dx,e.y+dt*(e.dy-38*dt),e.z+dt*e.dz,e.size,0,3)
    end
  end
  for i=1,jetCount do
    local j=jets[i]
    gl.Color(.09,.56,1,.76*j.alpha)
    sprite(j.x,j.y,j.z,6.7,0,3)
    for i=0,4 do
      local t=i*.2
      local d=t*j.span
      gl.Color(.62-.6*t,.91-.42*t,1,j.alpha*(1-t))
      sprite(j.x+d*j.dx,j.y+d*j.dy,j.z+d*j.dz,3.1-1.3*t,0,3)
    end
  end
end

function drive.draw()
  if hidden then return end
  local camera=S.GetCameraVectors()
  right,up=camera.right,camera.up
  gl.DepthTest(true)
  gl.DepthMask(false)
  gl.Texture(atlas)
  gl.Blending("alpha")
  gl.BeginEnd(GL.QUADS,drawMarks)
  gl.BeginEnd(GL.QUADS,drawPlumes)
  gl.Blending("alpha_add")
  gl.BeginEnd(GL.QUADS,drawLight)
  gl.Texture(false)
  gl.Blending("alpha")
  gl.Color(1,1,1,1)
  gl.DepthTest(false)
end

function drive.shutdown()
  reset()
  gl.DeleteTexture(atlas)
end

return drive
