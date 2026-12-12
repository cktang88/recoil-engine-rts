-- Mark disturbed terrain on the actual height grid. Keep one display list
-- per touched tile so overlapping edits never stack layers of dirt.
local S=Spring
local soil={}
local tiles={}
local span,step=128,8
local texture="ui/soil.png"
local min,max,abs=math.min,math.max,math.abs

local function vertex(x,z)
  local h=S.GetGroundHeight(x,z)
  local change=h-S.GetGroundOrigHeight(x,z)
  local nx,ny,nz=S.GetGroundNormal(x,z)
  local light=max(.27,min(1.32,ny*.86-.94*nx-.88*nz))
  if change<0 then light=light*.72 end
  gl.Color(light,light,light,min(.87,abs(change)*.087))
  gl.TexCoord(x/192,z/192)
  gl.Vertex(x,h+.68,z)
end

local function surface(x,z)
  for b=z,z+span-step,step do
    gl.BeginEnd(GL.TRIANGLE_STRIP,function()
      for a=x,x+span,step do
        vertex(a,b)
        vertex(a,b+step)
      end
    end)
  end
end

local function mark(active,x,z,ex,ez,r)
  for a=math.floor((min(x,ex)-r)/span),math.ceil((max(x,ex)+r)/span)-1 do
    for b=math.floor((min(z,ez)-r)/span),math.ceil((max(z,ez)+r)/span)-1 do
      local key=b*Game.mapSizeX+a
      tiles[key]=tiles[key] or {x=a*span,z=b*span}
      active[key]=true
    end
  end
end

local last=-1
function soil.draw(rule,radius)
  local frame=S.GetGameFrame()
  if frame>=last+6 then
    local active={}
    for i=1,rule("earthCount") do
      local pre="earth"..i
      mark(active,rule(pre.."x"),rule(pre.."z"),rule(pre.."ex"),rule(pre.."ez"),radius)
    end
    -- The rendered height grid can trail the synced timer by a few
    -- frames, so refresh through the final interpolation as well.
    for k in pairs(active) do tiles[k].untilFrame=frame+30 end
    for k,t in pairs(tiles) do
      -- Periodically resample finished tiles for later shell impacts.
      if frame<=t.untilFrame or (math.floor(frame/6)+k)%20==0 then
        if t.id then gl.DeleteList(t.id) end
        t.id=gl.CreateList(surface,t.x,t.z)
      end
    end
    last=frame
  end
  if not next(tiles) then return end
  gl.DepthTest(true)
  gl.DepthMask(false)
  gl.Blending("alpha")
  gl.Texture(texture)
  for _,t in pairs(tiles) do
    if t.id and S.IsSphereInView(t.x+64,S.GetGroundHeight(t.x+64,t.z+64),t.z+64,160) then
      gl.CallList(t.id)
    end
  end
  gl.Texture(false)
  gl.Color(1,1,1,1)
  gl.DepthTest(false)
end

function soil.reset()
  for _,t in pairs(tiles) do if t.id then gl.DeleteList(t.id) end end
  tiles,last={},-1
end

return soil
