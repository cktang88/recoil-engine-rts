-- Client-side armor response. Ejected metal travels in world space while
-- the struck patch follows the unit. No simulation transforms are changed.
local M={}
local S=Spring
local abs,min,max,sqrt,sin,cos=math.abs,math.min,math.max,math.sqrt,math.sin,math.cos
local hits,bursts={},{}
local maxBursts=64
local clock,started=-1,false
local loc,rock,noted

local function impact(_,id,def,frame,damage,emp,x,y,z,dx,dy,dz)
  local ud=UnitDefs[def]
  if not ud or damage<=0 or ud.name=="relay" then return end
  local width,height,depth=S.GetUnitCollisionVolumeData(id)
  if not width then return end
  local prev=hits[id]
  if prev and frame-prev.frame<2 and prev.damage>=damage then return end
  -- Constrain direct hits, splash and beam endpoints to the visible side
  -- of the cylindrical armor envelope. Avoid placing sparks inside a hull.
  local horizontal=sqrt(dx*dx+dz*dz)
  local r=.5*min(width,depth)
  local nx,nz=0,0
  if horizontal>.01 then nx,nz=dx/horizontal,dz/horizontal end
  local exaggeration=min(1,sqrt(damage/300))
  local force=emp and .5 or min(1,sqrt(damage/ud.health)*2.3)
  local extent=min(1,.5/sqrt((dx/width)^2+(dz/depth)^2+1e-6),height*.48/max(.01,abs(dy)))
  local hx,hy,hz=dx*extent,dy*extent,dz*extent
  if abs(hy)<.44*height and horizontal>0 then
    local lift=max(0,r*.85-sqrt(hx*hx+hz*hz))
    hx,hz=hx+nx*lift,hz+nz*lift
  end
  local h={frame=frame,damage=damage,emp=emp,dx=hx,dy=hy,dz=hz,
    nx=nx,nz=nz,height=height,
    kick=ud.canMove and min(4.2,height*.09)*(.38+.62*force) or 0,
    power=.36+.64*exaggeration}
  hits[id]=h
  local px,py,pz=x+hx,y+hy,z+hz
  if not S.IsSphereInView(px,py,pz,135) then return end
  if not noted then S.Echo("CALDERA armor contact",ud.name) noted=true end
  if #bursts>=maxBursts then table.remove(bursts,1) end
  local burst={x=px,y=py,z=pz,at=frame,emp=emp}
  bursts[#bursts+1]=burst
  -- Fan chips out of the contact plane. The longer, faster chips cool
  -- through amber. A few skim along the plating at grazing angles.
  local seed=id*2.67+frame*.37
  for i=1,math.floor(5+10*exaggeration) do
    local a=seed+i*2.39996
    local speed=(2.1+3.9*h.power)*(.72+.35*sin(a*7))
    local lateral=sin(a)*speed
    local normal=(.22+.59*abs(cos(a)))*speed
    local up=(.4+.54*cos(3.12*a))*speed
    burst[i]={nx*normal-nz*lateral,up,nz*normal+nx*lateral,
      (emp and 6 or 10)+4*sin(a*2.34),.48+.31*cos(a*.81)}
  end
end

function M.start(shader)
  loc=gl.GetUniformLocation(shader,"hitPatch")
  rock=gl.GetUniformLocation(shader,"hitMotion")
  gadgetHandler:AddSyncAction("armorhit",impact)
end

function M.update()
  local frame=S.GetGameFrame()+S.GetFrameTimeOffset()
  local active=S.GetGameRulesParam("started")==1
  if frame<clock-1 or (started and not active) then hits,bursts={},{} end
  clock,started=frame,active
  for id,h in pairs(hits) do
    if frame-h.frame>=22 then hits[id]=nil end
  end
  for i=#bursts,1,-1 do
    if frame-bursts[i].at>=15 then table.remove(bursts,i) end
  end
end

function M.bind(id,x,y,z)
  local h=hits[id]
  if not h then
    gl.Uniform(loc,0,0,0,0)
    gl.Uniform(rock,0,0,0,0)
    return
  end
  local t=max(0,clock-h.frame)
  local k=sin(t*.89)*math.exp(-.26*t)*h.kick
  local heat=h.power*(math.exp(-.43*t)+.31*math.exp(-.108*t))
  gl.Uniform(loc,x+h.dx,y+h.dy,z+h.dz,h.emp and -heat or heat)
  gl.Uniform(rock,-k*h.nx,-k*h.nz,y,1/h.height)
end

local color,vertex,uv=gl.Color,gl.Vertex,gl.TexCoord
local function streaks(cx,cy,cz)
  for _,b in ipairs(bursts) do
    local t=max(0,clock-b.at)
    local u,v,w=cx-b.x,cy-b.y,cz-b.z
    local range=sqrt(u*u+v*v+w*w)
    local scale=min(4,max(1,range/560))
    if range<4400 then
      for _,s in ipairs(b) do
        if t<s[4] then
          local dt=max(0,t-1.95)
          local x,y,z=b.x+s[1]*t,b.y+s[2]*t-.17*t*t,b.z+s[3]*t
          local a,d,e=b.x+s[1]*dt,b.y+s[2]*dt-.17*dt*dt,b.z+s[3]*dt
          local dx,dy,dz=x-a,y-d,z-e
          local i,j,k=dy*w-dz*v,dz*u-dx*w,dx*v-dy*u
          local cool=t/s[4]
          local width=(.53+s[5])*scale*(1-.45*cool)/max(.001,sqrt(i*i+j*j+k*k))
          i,j,k=i*width,j*width,k*width
          local r,g,blue=1,.96-.67*cool,.67*(1-cool)^3
          if b.emp then r,g,blue=.38,.82,1 end
          color(r,g*.55,blue*.32,.18*(1-cool))
          uv(.5,0) vertex(a-i*.24,d-j*.24,e-k*.24)
          uv(.5,1) vertex(a+i*.24,d+j*.24,e+k*.24)
          color(r,g,blue,1-cool*cool)
          uv(.5,1) vertex(x+i,y+j,z+k)
          uv(.5,0) vertex(x-i,y-j,z-k)
        end
      end
    end
  end
end

function M.draw()
  if #bursts==0 then return end
  gl.PushAttrib()
  gl.DepthTest(true)
  gl.DepthMask(false)
  gl.Culling(false)
  gl.Blending("alpha_add")
  gl.Texture("bitmaps/caldera/aura.png")
  gl.BeginEnd(GL.QUADS,streaks,S.GetCameraPosition())
  gl.Texture(false)
  gl.Color(1,1,1,1)
  gl.PopAttrib()
end
function M.remove(id) hits[id]=nil end
function M.release() gadgetHandler:RemoveSyncAction("armorhit") end
return M
