-- Unsynced aftermath only. The simulation clock freezes the whole effect
-- during pause, and permits analytic playback when the camera returns.
local wreckage={}
local S=Spring
local cfg=VFS.Include("config.lua")
local sin,cos,sqrt,pi=math.sin,math.cos,math.sqrt,math.pi
local min,max,floor=math.min,math.max,math.floor
local ground=S.GetGroundHeight
local vertex,color,uv=gl.Vertex,gl.Color,gl.TexCoord
local sites,visible,cursor,count={},{},0,0
local capacity,lifetime,gravity=40,25,205
local lastFrame,lastSecond=-1,-1
local right,up

local function clamp(x) return min(1,max(0,x)) end
local function reset()
  sites,visible,cursor,count={},{},0,0
  lastFrame,lastSecond=-1,-1
end

-- Store a ragged central burn, a copper-grey rim, and long soot streaks.
-- Each vertex samples the terrain just once, at the time of the blast.
local sectors=22
local function scorch(site,random)
  for i=1,sectors do
    local a=(i+random()*.49)*2*pi/sectors
    local r=site.radius*(.79+.43*random())
    local x,z=cos(a)*r,sin(a)*r
    local length=i%3==0 and 1.33+random()*.6 or .89+.29*random()
    for j=1,4 do
      local d=j==1 and .34 or j==2 and .58 or j==3 and .74 or length
      local k=4*i+j-4
      local point=site.rim[k] or {}
      site.rim[k]=point
      point.x,point.z=site.x+x*d,site.z+z*d
      point.y=ground(point.x,point.z)+.66
      point.soil=random()
    end
  end
end

-- Solve a ballistic segment, then refine its landing time using the actual
-- terrain at the projected impact. Keep three segments per tumbling shard.
local function flight(p,x,y,z,vx,vy,vz)
  local time=0
  for bounce=1,3 do
    local step=p[bounce] or {}
    p[bounce]=step
    local h=ground(x,z)+p.h*.69
    y=max(h,y)
    local dt=0
    for i=1,3 do
      dt=(vy+sqrt(max(0,vy*vy+2*gravity*(y-h))))/gravity
      h=ground(x+vx*dt,z+vz*dt)+p.h*.69
    end
    step.t,step.x,step.y,step.z=time,x,y,z
    step.vx,step.vy,step.vz=vx,vy,vz
    time=time+dt
    x,y,z=x+vx*dt,h,z+vz*dt
    vx,vy,vz=vx*.49,max(0,gravity*dt-vy)*.32,vz*.49
  end
  p.stop,p.endX,p.endY,p.endZ=time,x,y,z
end

function wreckage.destroyed(id,defID,team)
  local def=UnitDefs[defID]
  if not def or (team~=0 and team~=1) or S.GetGameRulesParam("started")~=1 then return end
  local unit=cfg.roster[def.name] or cfg.industry[def.name]
  local tower=def.name=="citadel"
  if not unit and not tower then return end
  if (S.GetGameRulesParam("seconds") or 0)<1 then return end
  if not tower and (S.GetGameRulesParam("winner") or -1)>=0 then return end
  local x,y,z=S.GetUnitPosition(id)
  if not x then return end
  local frame=S.GetGameFrame()
  local seed=(id*197+frame*73+team*41)%2147483646+1
  local function random()
    seed=seed*48271%2147483647
    return seed/2147483647
  end
  cursor=cursor%capacity+1
  local site=sites[cursor] or {rim={},pieces={}}
  sites[cursor]=site
  local radius=tower and 83 or unit.radius
  local scale=sqrt(radius/25)
  site.frame,site.x,site.y,site.z=frame,x,ground(x,z),z
  site.radius,site.scale,site.phase=radius*1.53,scale,random()*6.28
  site.n=min(16,5+floor(radius*.18))
  site.burn=7+scale*4
  site.height=max(0,y-site.y)
  scorch(site,random)
  for i=1,site.n do
    local p=site.pieces[i] or {points={}}
    site.pieces[i]=p
    local near=i<=3
    local length=near and radius*(.18+.14*random()) or scale*(1.75+random()*3.8)
    p.w,p.h,p.d=length*(.34+random()*.47),length*(.24+random()*.32),length
    p.still=false
    p.spin=(random()<.5 and -1 or 1)*(3.6+random()*8)
    p.phase=random()*2*pi
    p.skew=.31+.62*random()
    p.metal=.73+.41*random()
    p.cool=(near and site.burn or 2.6+random()*3.3)
    local a=site.phase+i*2.4+.43*random()
    local vx,vz=cos(a),sin(a)
    local speed=near and radius*(.16+.18*random()) or (34+66*random())*scale
    local lift=near and 16+21*random() or 44+65*random()
    local altitude=(tower and 115 or unit.height)*(.16+random()*.37)
    flight(p,x+vx*radius*.14,y+altitude,z+vz*radius*.14,vx*speed,lift,vz*speed)
  end
end

local function marks()
  for j=1,count do
    local site=visible[j]
    local fade=site.fade*clamp(site.age*4)
    local rim=site.rim
    local function paint(p,k)
      if k==0 then
        color(.015,.013,.011,fade*.95)
        vertex(site.x,site.y+.66,site.z)
        return
      elseif k==1 then color(.026,.021,.02,fade*(.81+p.soil*.13))
      elseif k==2 then color(.073,.054,.043,fade*(.45+p.soil*.23))
      elseif k==3 then color(.127,.101,.076,fade*(.19+p.soil*.21))
      else color(.14,.11,.084,0) end
      vertex(p.x,p.y,p.z)
    end
    -- Join adjacent ribbons with repeated end vertices, so all sites fit
    -- into a single strip without triangles stretching between explosions.
    for k=0,3 do
      paint(rim[k],k)
      for i=0,sectors do
        local base=(i%sectors)*4
        paint(rim[base+k],k)
        paint(rim[base+k+1],k+1)
      end
      paint(rim[k+1],k+1)
    end
  end
end

local function position(p,t)
  if t>=p.stop then return p.endX,p.endY,p.endZ end
  local arc=p[t>=p[3].t and 3 or t>=p[2].t and 2 or 1]
  local dt=t-arc.t
  local x,z=arc.x+arc.vx*dt,arc.z+arc.vz*dt
  local y=arc.y+(arc.vy-.5*gravity*dt)*dt
  return x,max(ground(x,z)+p.h*.64,y),z
end

-- Eight vertices form a fractured wedge. Pitch settles through the last
-- bounce. Keep transformed corners for the next frame and skip settled work.
local function corners(p,t)
  if p.still then return end
  local x,y,z=position(p,t)
  p.x,p.y,p.z=x,y,z
  local spin=min(t,p.stop)*p.spin
  local angle=p.phase+spin*.74
  local tilt=(p.skew-.54)*.93+p.spin*min(0,t-p.stop)
  local c,s,ct,st=cos(angle),sin(angle),cos(tilt),sin(tilt)
  local q=p.points
  for i=1,8 do
    local back=i%4==0 or i%4==1
    local dx=((i%4==1 or i%4==2) and -1 or 1)*p.w*(back and 1 or p.skew)
    local dy=(i<=4 and -1 or 1)*p.h
    local dz=(back and -1 or 1)*p.d
    if i==3 or i==7 then dz=dz*p.skew end
    if i>=5 then dx=dx*.77+p.h*.2 end
    local rz=dy*st+dz*ct
    local j=(i-1)*3
    q[j+1],q[j+2],q[j+3]=x+dx*c+rz*s,y+dy*ct-dz*st,z-dx*s+rz*c
  end
  p.still=t>=p.stop
  if p.still then
    -- A soft contact patch follows the long axis of each settled panel.
    local w,d=p.w*2.9,p.d*2.45
    for i=1,4 do
      local dx=(i>2 and w or -w)
      local dz=(i==1 or i==4) and -d or d
      local j=22+3*i
      q[j],q[j+2]=x+dx*c+dz*s,z-dx*s+dz*c
      q[j+1]=ground(q[j],q[j+2])+.57
    end
  end
end

local function contacts()
  for j=1,count do
    local site=visible[j]
    for i=1,site.drawN do
      local p=site.pieces[i]
      if p.still then
        local q=p.points
        color(.018,.012,.008,.84*site.fade*clamp((site.age-p.stop)*9))
        uv(.751,.004) vertex(q[25],q[26],q[27])
        uv(.999,.004) vertex(q[28],q[29],q[30])
        uv(.999,.996) vertex(q[31],q[32],q[33])
        uv(.751,.996) vertex(q[34],q[35],q[36])
      end
    end
  end
end

local function face(q,a,b,c,d)
  vertex(q[a],q[a+1],q[a+2]) vertex(q[b],q[b+1],q[b+2])
  vertex(q[c],q[c+1],q[c+2]) vertex(q[d],q[d+1],q[d+2])
end

local function metal(opaque)
  for j=1,count do
    local site=visible[j]
    if (site.fade>=1)==opaque then
      for i=1,site.drawN do
        local p=site.pieces[i]
        local heat=clamp(1-site.age/p.cool)^2
        local q,m,f=p.points,p.metal,site.fade
        color(.041+.12*heat,.038,.04,f)
        face(q,1,4,7,10)
        face(q,1,4,16,13)
        color(.113*m+.34*heat,.102*m+.04*heat,.096*m,f)
        face(q,4,7,19,16)
        face(q,10,1,13,22)
        color(.165*m+.69*heat,.148*m+.22*heat,.14*m+.04*heat,f)
        face(q,7,10,22,19)
        color(.103*m+.21*heat,.095*m+.027*heat,.09*m,f)
        face(q,13,16,19,22)
      end
    end
  end
end

local function sprite(x,y,z,size,angle,light)
  local c,s=cos(angle)*size,sin(angle)*size
  local a,b=c+s,c-s
  local dx,dy,dz=right[1]*b+up[1]*a,right[2]*b+up[2]*a,right[3]*b+up[3]*a
  local ux,uy,uz=right[1]*a-up[1]*b,right[2]*a-up[2]*b,right[3]*a-up[3]*b
  local u=light and .75 or .25
  uv(u+.001,.004) vertex(x-dx,y-dy,z-dz)
  uv(u+.249,.004) vertex(x+ux,y+uy,z+uz)
  uv(u+.249,.996) vertex(x+dx,y+dy,z+dz)
  uv(u+.001,.996) vertex(x-ux,y-uy,z-uz)
end

local function plumes()
  for j=1,count do
    local site=visible[j]
    local t,k=site.age,site.scale
    if t<site.burn+3 then
      -- Stagger short overlapping curls. Packets widen and bend downwind
      -- as their initial vertical velocity decays.
      for i=1,7 do
        local phase=site.phase+i*2.4
        local age=(t+i*.46)%3.22
        local life=age/3.22
        local power=clamp(1-(t-age)/site.burn)
        if age<t and power>0 then
          local size=(12+life*26)*k
          local x=site.x+k*(cos(phase+2*life)*7+age*age*2.8)
          local z=site.z+k*(sin(phase+2*life)*8+age*3)
          local y=site.y+k*(7+age*(23-2.2*age))
          color(.112+.16*life,.105+.15*life,.105+.16*life,
                .49*power*site.fade*sin(pi*life)^.72)
          sprite(x,y,z,size,phase+age*.48,false)
        end
      end
    end
  end
end

local function embers()
  for j=1,count do
    local site=visible[j]
    local t,k=site.age,site.scale
    if t<site.burn then
      for i=1,site.drawN do
        local p=site.pieces[i]
        local heat=clamp(1-t/p.cool)*site.fade
        if heat>0 then
          local pulse=heat*(.72+.18*sin(18*t+i)+.09*cos(31*t+i))
          color(1,.18,.022,.54*pulse)
          sprite(p.x,p.y+p.h,p.z,p.d*1.95,0,true)
          color(1,.52,.105,pulse)
          sprite(p.x,p.y+p.h,p.z,p.d*.65,0,true)
        end
      end
      for i=1,8 do
        local phase=i*2.4+site.phase
        local age=(t*(.68+.11*(i%4))+i*.31)%1
        local reach=k*(5+age*(14+5*sin(phase)))
        local y=site.y+k*(3+age*(65+22*sin(phase)-60*age))
        color(1,.39,.047,clamp(1-t/site.burn)*site.fade*(1-age*age))
        sprite(site.x+reach*cos(phase),y,site.z+reach*sin(phase),3.3*k,0,true)
      end
    end
  end
end

function wreckage.draw(playing)
  local frame=S.GetGameFrame()
  local seconds=S.GetGameRulesParam("seconds") or 0
  if not playing or frame<lastFrame or seconds<lastSecond then
    if cursor~=0 or lastFrame~=-1 then reset() end
    return
  end
  lastFrame,lastSecond=frame,seconds
  if cursor==0 then return end
  local x,y,z=S.GetCameraPosition()
  local at=frame+S.GetFrameTimeOffset()
  count=0
  for _,site in ipairs(sites) do
    local age=(at-site.frame)/30
    if age>=0 and age<lifetime and S.IsSphereInView(site.x,site.y,site.z,310+site.height) then
      local d=sqrt((x-site.x)^2+(y-site.y)^2+(z-site.z)^2)
      if d<3900 then
        count=count+1
        visible[count]=site
        site.age,site.fade=age,clamp((lifetime-age)/5)*clamp((3900-d)/900)
        site.drawN=d<2150 and site.n or 3
        for i=1,site.drawN do corners(site.pieces[i],age) end
      end
    end
  end
  if count==0 then return end
  local camera=S.GetCameraVectors()
  right,up=camera.right,camera.up
  gl.PushAttrib()
  gl.DepthTest(true)
  gl.DepthMask(false)
  gl.Culling(false)
  gl.Texture(false)
  gl.Blending("alpha")
  gl.BeginEnd(GL.TRIANGLE_STRIP,marks)
  gl.Texture("ui/drive/particles.png")
  gl.BeginEnd(GL.QUADS,contacts)
  gl.Texture(false)
  gl.DepthMask(true)
  gl.BeginEnd(GL.QUADS,metal,true)
  -- Fading fragments must not leave invisible occluders in the depth buffer.
  gl.DepthMask(false)
  gl.BeginEnd(GL.QUADS,metal,false)
  gl.Texture("ui/drive/particles.png")
  gl.BeginEnd(GL.QUADS,plumes)
  gl.Blending("alpha_add")
  gl.BeginEnd(GL.QUADS,embers)
  gl.Texture(false)
  gl.PopAttrib()
end

return wreckage
