-- Local contrails. Only cache positions observed in the player's view.
local S=Spring
local sin,cos,sqrt,max,min=math.sin,math.cos,math.sqrt,math.max,math.min
local color,uv,vertex=gl.Color,gl.TexCoord,gl.Vertex
local tempest,lance,titan={life=38},{life=17},{life=13}
local lightRound={life=2.6,width=1.8}
local burstRound={life=3.1,width=2.5}
local heavyRound={life=4,width=3.4}
local types={}
for name,profile in pairs({tempest=tempest,lance=lance,titan=titan,
    mite=lightRound,wisp=lightRound,strider=burstRound,citadel=burstRound,
    bastion=heavyRound,kiln=heavyRound,skate=tempest,breaker=lance,harrow=lance,
    anvil=heavyRound,warden=burstRound,lynx=lightRound,osprey=burstRound,jackal=lightRound}) do
  types[UnitDefNames[name].weapons[1].weaponDef]=profile
end

-- Each slot holds a circular buffer of one position per simulation frame.
-- Leave the last samples in place to dissipate after impact.
local paths,active={},{}
local capacity,history=64,40
local frame,now=-1,0
local function sample(id,profile,x,y,z)
  local p=active[id]
  if p and (p.profile~=profile or frame-p.at>6 or
      (x-p.x)^2+(y-p.y)^2+(z-p.z)^2>(42*(frame-p.at)+8)^2) then
    active[id]=nil
    p=nil
  end
  if not p then
    for i=1,capacity do
      if not paths[i] or not paths[i].id then
        p=paths[i] or {}
        paths[i],active[id]=p,p
        p.id,p.profile,p.count,p.index=id,profile,0,0
        p.x,p.y,p.z=x,y,z
        p.phase=id*1.479
        break
      end
    end
    if not p then return end
  end
  local delta=p.count==0 and 1 or frame-p.at
  local ox,oy,oz=p.x,p.y,p.z
  for i=1,delta do
    p.index=p.index%history+1
    local q=p[p.index] or {}
    p[p.index]=q
    local f=i/delta
    q.x,q.y,q.z=ox+(x-ox)*f,oy+(y-oy)*f,oz+(z-oz)*f
    q.at=frame-delta+i
    q.phase=p.phase+q.at*1.85
    p.count=min(history,p.count+1)
  end
  p.at,p.x,p.y,p.z=frame,x,y,z
  p.vx,p.vy,p.vz=S.GetProjectileVelocity(id)
  if not p.vx then p.vx,p.vy,p.vz=0,0,0 end
end

local function update()
  for _,p in ipairs(paths) do
    if p.id and frame-p.at>p.profile.life then
      if active[p.id]==p then active[p.id]=nil end
      p.id=nil
    end
  end
  for _,id in ipairs(S.GetVisibleProjectiles(-1,true,true,false) or {}) do
    local profile=types[S.GetProjectileDefID(id)]
    if profile then
      local x,y,z=S.GetProjectilePosition(id)
      if x then sample(id,profile,x,y,z) end
    end
  end
end

local right,up,cx,cy,cz
local function puff(x,y,z,r,angle,tile)
  local c,s=cos(angle)*r,sin(angle)*r
  local a,b=c+s,c-s
  local dx,dy,dz=a*right[1]+b*up[1],a*right[2]+b*up[2],a*right[3]+b*up[3]
  local ux,uy,uz=b*right[1]-a*up[1],b*right[2]-a*up[2],b*right[3]-a*up[3]
  uv(tile+.001,.004) vertex(x-dx,y-dy,z-dz)
  uv(tile+.249,.004) vertex(x+ux,y+uy,z+uz)
  uv(tile+.249,.996) vertex(x+dx,y+dy,z+dz)
  uv(tile+.001,.996) vertex(x-ux,y-uy,z-uz)
end

-- Sample the vertical diameter of the soft light tile across the ribbon.
-- Its width is perpendicular to both the line of sight and the local path.
local spine,coil={},{}
local function strip(edge,x,y,z,tx,ty,tz,r,g,b,w0,w1,a0,a1)
  local dx,dy,dz=tx-x,ty-y,tz-z
  local vx,vy,vz=cx-x,cy-y,cz-z
  local ax,ay,az=dy*vz-dz*vy,dz*vx-dx*vz,dx*vy-dy*vx
  local len=sqrt(ax*ax+ay*ay+az*az)
  if len<.001 then return end
  local inv=1/len
  ax,ay,az=ax*inv,ay*inv,az*inv
  -- Share the previous cross-section, keeping the outside of bends closed.
  local bx,by,bz=ax,ay,az
  if edge[1] then
    bx,by,bz=edge[1],edge[2],edge[3]
    if ax*bx+ay*by+az*bz<0 then ax,ay,az=-ax,-ay,-az end
  end
  edge[1],edge[2],edge[3]=ax,ay,az
  color(r,g,b,a0)
  uv(.875,.004) vertex(x-bx*w0,y-by*w0,z-bz*w0)
  uv(.875,.996) vertex(x+bx*w0,y+by*w0,z+bz*w0)
  color(r,g,b,a1)
  uv(.875,.996) vertex(tx+ax*w1,ty+ay*w1,tz+az*w1)
  uv(.875,.004) vertex(tx-ax*w1,ty-ay*w1,tz-az*w1)
end

local function smoke()
  for _,p in ipairs(paths) do
    if p.id and p.profile==tempest then
      for i=p.count-1,0,-1 do
        local q=p[(p.index-i-1)%history+1]
        local age=(now-q.at)/tempest.life
        if age<1 then
          -- Advection is shared across a salvo. Individual vortices spread
          -- laterally, rise, and leave an illuminated upper lip.
          local a=q.phase
          local x=q.x+age*(22+6*sin(a))
          local y=q.y+age*(15+4*cos(a))
          local z=q.z+age*(7+5*sin(a*1.8))
          local r=(10+age*14)*(1+.17*sin(a*2.1))
          local alpha=(1-age)^1.3*min(1,age*12)
          color(.067,.065,.078,.72*alpha)
          puff(x,y,z,r,a+age*1.7,.25)
          color(.91,.84,.74,.42*alpha)
          puff(x+1.8*sin(a),y+r*.37,z-r*.24,r*.81,-a-age,.25)
        end
      end
    end
  end
end

local function trail(p)
  local offset=frame==p.at and now-frame or 0
  local x,y,z=p.x+p.vx*offset,p.y+p.vy*offset,p.z+p.vz*offset
  local scale=min(3,max(1,sqrt((cx-x)^2+(cy-y)^2+(cz-z)^2)/1300))
  local profile=p.profile
  local t=(now-p.at-offset)/profile.life
  if t>=1 then return end
  spine[1],coil[1]=nil,nil
  if profile==tempest then
    color(1,.43,.075,.88*max(0,1-t*9))
    puff(x,y,z,16*scale,0,.75)
  end
  for i=0,p.count-1 do
    local q=p[(p.index-i-1)%history+1]
    local u=min(1,(now-q.at)/profile.life)
    local tx,ty,tz=q.x,q.y,q.z
    if profile==tempest then
      tx,ty,tz=tx+22*u,ty+15*u,tz+7*u
      local a,b=max(0,1-3.8*t),max(0,1-3.8*u)
      if a>0 then
        strip(spine,x,y,z,tx,ty,tz,1,.36,.045,9*scale*a,9*scale*b,.83*a,.83*b)
        strip(coil,x,y,z,tx,ty,tz,1,.83,.48,3.8*scale*a,3.8*scale*b,.88*a*a,.88*b*b)
      end
    elseif profile.width then
      -- Short phosphor trace behind a visible round, fading at the tail.
      local a,b=1-t,1-u
      local w=profile.width*scale
      strip(spine,x,y,z,tx,ty,tz,1,.8,.43,w*a,w*b,.95*a,.95*b)
      strip(coil,x,y,z,tx,ty,tz,1,.34,.06,w*2.4*a,w*2.4*b,.32*a*a,.32*b*b)
    elseif profile==lance then
      local a,b=1-t,1-u
      strip(spine,x,y,z,tx,ty,tz,1,.66,.14,4*scale*a,4*scale*b,.95*a,.95*b)
      strip(coil,x,y,z,tx,ty,tz,1,.34,.04,11*scale*a,11*scale*b,.27*a*a,.27*b*b)
    else
      local a,b=1-t,1-u
      strip(spine,x,y,z,tx,ty,tz,1,.89,.62,4.6*scale*a,4.6*scale*b,.98*a,.98*b)
      strip(coil,x,y,z,tx,ty,tz,1,.28,.04,10*scale*a,10*scale*b,.42*a*a,.42*b*b)
    end
    if u>=1 or (profile==tempest and u>.27) then break end
    x,y,z,t=tx,ty,tz,u
  end
end

local function light()
  for _,p in ipairs(paths) do
    if p.id then trail(p) end
  end
end

return function(playing)
  local tick=S.GetGameFrame()
  if not playing or tick<frame then
    if #paths>0 then paths,active={},{} end
    frame=-1
    if not playing then return end
  end
  local _,_,paused=S.GetGameSpeed()
  if frame~=tick then
    frame,now=tick,tick
    update()
  end
  if not next(active) then return end
  if not paused then now=frame+max(0,S.GetFrameTimeOffset()) end
  cx,cy,cz=S.GetCameraPosition()
  local camera=S.GetCameraVectors()
  right,up=camera.right,camera.up
  gl.DepthTest(true)
  gl.DepthMask(false)
  gl.Texture("ui/drive/particles.png")
  gl.Blending("alpha")
  gl.BeginEnd(GL.QUADS,smoke)
  gl.Blending("alpha_add")
  gl.BeginEnd(GL.QUADS,light)
  gl.Texture(false)
  gl.Blending("alpha")
  gl.Color(1,1,1,1)
  gl.DepthTest(false)
end
