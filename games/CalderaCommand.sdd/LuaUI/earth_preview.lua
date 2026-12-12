-- Read-only construction ghost. The same height constraints and protected
-- foundations that shape a real order also shape the wireframe.
local M={}
local S=Spring
local abs,max,min,sqrt=math.abs,math.max,math.min,math.sqrt
local function snap(v) return math.floor(v/8+.5)*8 end
local function mesh(job)
  local grid,paths={},{}
  local low,high=0,0
  for _,p in ipairs(job.points) do
    local delta=p.goal-p.h
    low,high=min(low,delta),max(high,delta)
    -- Sample a 16-unit grid. Store the subset of the field that actually
    -- changes so shallow cuts remain legible and drawing stays inexpensive.
    if p.x%16==job.x%16 and p.z%16==job.z%16 then
      local row=grid[p.z] or {}
      grid[p.z],row[p.x]=row,p
      for k=1,2 do
        local q=k==1 and row[p.x-16] or nil
        if k==2 and grid[p.z-16] then q=grid[p.z-16][p.x] end
        if q and (abs(delta)>.01 or abs(q.goal-q.h)>.01) then
          paths[#paths+1]={q,p,delta+q.goal-q.h>=0}
        end
      end
    end
  end
  return paths,low,high
end

local last
function M.clear() last=nil end

function M.sample(works,kind,a,b,dragging,cash,clock,commit)
  local x,z=snap(a[1]),snap(a[3])
  local ex,ez=x,z
  if kind=="ramp" and dragging then ex,ez=snap(b[1]),snap(b[3]) end
  local paid=cash>=works.cost
  if last and last.kind==kind and last.paid==paid and last.dragging==dragging then
    local same=last.x==x and last.z==z and last.ex==ex and last.ez==ez
    -- Recheck stationary pointers as support units move or construction ends.
    if same and clock-last.time<(commit and .08 or .34) then return last end
    if not same and not commit and clock-last.time<.06 then return last end
  end
  local v={kind=kind,x=x,z=z,ex=ex,ez=ez,time=clock,paid=paid,dragging=dragging}
  last=v
  v.h=S.GetGroundHeight(x,z)
  v.eh=S.GetGroundHeight(ex,ez)
  v.length=sqrt((ex-x)^2+(ez-z)^2)
  -- A ramp has no endpoint yet. Check support before asking for the drag.
  if kind=="ramp" and not dragging then
    if not paid then v.error="INSUFFICIENT ALLOY"
    elseif min(x,z,Game.mapSizeX-x,Game.mapSizeZ-z)<works.radius then v.error="OUTSIDE BUILD AREA"
    else
      v.error="MOVE A GROUND UNIT CLOSER"
      for _,id in ipairs(S.GetUnitsInCylinder(x,z,works.range,0)) do
        local def=UnitDefs[S.GetUnitDefID(id)]
        if def and not def.canFly then v.error=nil break end
      end
    end
    return v
  end
  local job,reason=works.preview({team=0,cash=cash},kind,x,z,ex,ez)
  if not job then v.error=reason return v end
  v.lines,v.low,v.high=mesh(job)
  return v
end

function M.status(v,works)
  if not v then return "START WITHIN "..works.range.." OF A FRIENDLY GROUND UNIT" end
  local distance=v.kind=="ramp" and v.dragging and string.format("%.0f LENGTH    /    ",v.length) or ""
  if v.error then
    if v.error=="MOVE A GROUND UNIT CLOSER" then
      return distance.."MOVE A GROUND UNIT WITHIN "..works.range.." OF THE START"
    end
    return distance..v.error
  end
  if v.kind=="ramp" then
    if not v.dragging then return string.format("START HEIGHT %.1f    /    DRAG %d TO %d UNITS",v.h,works.minLength,works.maxLength) end
    return distance..string.format("HEIGHT %.1f TO %.1f    /    RELEASE TO BUILD",v.h,v.eh)
  end
  local delta=v.kind=="lower" and v.low or v.high
  if v.kind=="level" then return string.format("TARGET %.1f    /    CUT %.1f    /    FILL %.1f    /    CLICK TO LEVEL",v.h,-v.low,v.high) end
  return string.format("HEIGHT %.1f    /    UP TO %+.1f    /    CLICK TO %s",v.h,delta,v.kind:upper())
end

function M.draw(v,works,ring,color,cyan,gold,red)
  local c=v.error and red or cyan
  ring(v.x,v.z,works.range,c,.35)
  ring(v.x,v.z,works.radius,c,.93)
  if v.kind=="ramp" then
    ring(v.x,v.z,works.minLength,c,.42)
    ring(v.x,v.z,works.maxLength,c,.48)
    if v.dragging then
      ring(v.ex,v.ez,works.radius,c,.86)
      color(c,.95)
      gl.BeginEnd(GL.LINES,function()
        gl.Vertex(v.x,v.h+4,v.z) gl.Vertex(v.ex,v.eh+4,v.ez)
      end)
    end
  end
  if not v.lines then return end
  -- Depth testing is disabled here to show excavation below the ground.
  gl.LineWidth(1.2)
  gl.BeginEnd(GL.LINES,function()
    for _,seg in ipairs(v.lines) do
      local p,q=seg[1],seg[2]
      color(seg[3] and cyan or gold,.82)
      gl.Vertex(p.x,p.goal+2,p.z) gl.Vertex(q.x,q.goal+2,q.z)
      if p.z==q.z and (p.x-v.x)%64==0 and (p.z-v.z)%64==0 and abs(p.h-p.goal)>3 then
        color(seg[3] and cyan or gold,.55)
        gl.Vertex(p.x,p.goal+2,p.z) gl.Vertex(p.x,p.h+2,p.z)
      end
    end
  end)
  gl.LineWidth(2)
end
return M
