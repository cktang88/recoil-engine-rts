-- Presentation only. Distances are world units, marker sizes are HUD pixels.
local M={}
local floor,min,max=math.floor,math.min,math.max

-- Recoil's Spring controller caps distance at 1.333 map widths. Widen the
-- lens at the long end and bias the ground focus towards the command tray
-- so Tab can show both edges of the map in the usable part of the viewport.
function M.lens(d,limit,h,clean)
    local t=min(1,max(0,(d/limit-.56)/.44))
    t=t*t*(3-2*t)
    local top,bottom=clean and 0 or 85,clean and 0 or 274
    local span=max(2*limit*math.tan(math.rad(22.5)),limit/1.333*h/(h-top-bottom-54))
    local angle=45+t*(math.deg(2*math.atan(.5*span/limit))-45)
    local view=2*d*math.tan(math.rad(.5*angle))
    return angle,view*(bottom-top)*.5/h*t,view
end

-- Anchor successive zoom steps under the pointer, even through the wider
-- overview lens. Do not drift farther when the zoom limit is reached.
function M.anchor(x,z,px,pz,angle,d,nextD,limit,h,clean)
    local _,shift,width=M.lens(d,limit,h,clean)
    local _,nextShift,nextWidth=M.lens(nextD,limit,h,clean)
    local fraction=nextWidth/width
    local offset=nextShift-shift*fraction
    return px+(x-px)*fraction+math.sin(angle)*offset,
           pz+(z-pz)*fraction-math.cos(angle)*offset
end

-- Group like classes first. Hashing in screen space keeps dense formation
-- work proportional to the visible count regardless of the map footprint.
local bins,markers,groups,grid,reserved={},{},{},{},{}
local classes={[0]={},[1]={}}
local function key(x,y) return floor(x/32)+floor(y/24)*4096 end
function M.reset()
    bins,markers,groups,grid,reserved={},{},{},{},{}
    classes={[0]={},[1]={}}
end

function M.class(team,name)
    return classes[team][name]
end

-- Reserve room for strategic objectives and clickable factory labels.
function M.reserve(x,y,halfWidth,halfHeight)
    for row=floor((y-halfHeight-11)/24),floor((y+halfHeight+11)/24) do
        for col=floor((x-halfWidth-15)/32),floor((x+halfWidth+15)/32) do
            local k=col+4096*row
            reserved[k]=reserved[k] or {}
            table.insert(reserved[k],{x,y,halfWidth+15,halfHeight+11})
        end
    end
end

function M.add(team,name,id,x,y,selected,hp)
    local ids=classes[team][name] or {}
    ids[#ids+1]=id
    classes[team][name]=ids
    local k=key(x,y)
    local bin=bins[k]
    if not bin then bin={} bins[k]=bin end
    local label=team..name
    local g=bin[label]
    if not g then
        g={x=0,y=0,name=name,team=team,ids={},health=1}
        groups[#groups+1]=g
        bin[label]=g
    end
    g.ids[#g.ids+1]=id
    g.health=min(g.health,hp)
    g.selected=g.selected or selected
    g.x,g.y=g.x+x,g.y+y
end

-- A class chip can move one cell to avoid a neighbor. When all cells are
-- occupied, consolidate into a nearby friendly stack, never an enemy stack.
local offsets={{0,0},{0,1},{1,0},{0,-1},{-1,0},{1,1},{1,-1},{-1,1},{-1,-1},
               {0,2},{0,-2},{2,0},{-2,0},{1,2},{1,-2},{-1,2},{-1,-2}}
local function larger(a,b)
    if #a.ids~=#b.ids then return #a.ids>#b.ids end
    return a.ids[1]<b.ids[1]
end
function M.layout()
    table.sort(groups,larger)
    for _,g in ipairs(groups) do
        local n=#g.ids
        local x,y=g.x/n,g.y/n
        local join,found
        for i,delta in ipairs(offsets) do
            if i>9 and join then break end
            local a,b=x+delta[1]*32,y+delta[2]*24
            local k=key(a,b)
            local occupied=false
            if reserved[k] then
                for _,r in ipairs(reserved[k]) do
                    if math.abs(a-r[1])<r[3] and math.abs(b-r[2])<r[4] then occupied=true break end
                end
            end
            for row=-4096,4096,4096 do
                for col=-1,1 do
                    local other=grid[k+row+col]
                    if other and math.abs(a-other.x)<32 and math.abs(b-other.y)<24 then
                        occupied=true
                        if not join and other.team==g.team then join=other end
                    end
                end
            end
            if not occupied then
                g.x,g.y,g.ax,g.ay=a,b,x,y
                markers[#markers+1]=g
                grid[k]=g
                found=true
                break
            end
        end
        if not found then
            if join then
                for _,id in ipairs(g.ids) do join.ids[#join.ids+1]=id end
                join.health=min(join.health,g.health)
                join.selected=join.selected or g.selected
                join.mixed=join.mixed or join.name~=g.name
            else
                -- A surrounded lone enemy must remain visible and selectable.
                g.x,g.y,g.ax,g.ay=x,y,x,y
                markers[#markers+1]=g
            end
        end
    end
    return markers
end

function M.pick(x,y,team)
    for i=#markers,1,-1 do
        local g=markers[i]
        if (not team or g.team==team) and math.abs(x-g.x)<=15 and math.abs(y-g.y)<=11 then return g end
    end
end

-- Each class has a unique glyph, readable without a texture atlas. A run
-- of quads represents each stencil. Draw all chips in one geometry pass.
local shapes={
    mite={{-5,-2,-2,2},{-1,-5,1,5},{2,-2,5,2}},
    wisp={{-6,2,-3,5},{-3,-1,0,2},{0,-4,3,-1},{3,-1,6,2},{6,2,8,5}},
    strider={{-6,-5,-3,5},{-3,1,3,4},{3,-5,6,5}},
    bastion={{-6,1,6,5},{-6,-4,-3,1},{-1,-4,1,1},{3,-4,6,1}},
    lance={{-6,-5,-2,-2},{-2,-2,2,2},{2,2,6,5}},
    kiln={{-6,-4,6,-1},{-6,-1,-3,5},{-1,-1,1,3},{3,-1,6,5}},
    needle={{-6,-1,6,1},{-1,-6,1,6},{-3,-3,3,3}},
    arc={{-2,-5,2,5},{-6,0,6,2},{-7,-2,-5,0},{5,-2,7,0}},
    mender={{-6,-2,6,2},{-2,-6,2,6}},
    aegis={{-6,2,6,5},{-6,-3,-3,2},{3,-3,6,2},{-3,-5,3,-2}},
    tempest={{-6,-5,-3,-1},{-1,-5,2,-1},{4,-5,7,-1},{-6,1,-3,5},{-1,1,2,5},{4,1,7,5}},
    titan={{-7,2,7,5},{-2,-5,2,2},{-7,-4,-5,0},{5,-4,7,0}},
    pike={{-6,-5,-3,2},{3,-5,6,2},{-3,-3,3,0},{-1,0,1,6}},
    jackal={{-6,-4,-3,-1},{-6,1,-3,4},{3,-4,6,-1},{3,1,6,4},{-1,-5,1,5}},
    lynx={{-5,-5,-2,4},{2,-5,5,4},{-2,-1,2,1},{-2,3,2,6}},
    locust={{-6,-5,-3,-2},{3,-5,6,-2},{-6,2,-3,5},{3,2,6,5},{-3,-2,3,2}},
    anvil={{-7,1,7,5},{-3,-2,3,1},{-5,-5,5,-2}},
    harrow={{-6,-5,-3,5},{3,-5,6,5},{-3,-1,3,1}},
    breaker={{-7,-5,7,-2},{-4,-2,0,1},{0,1,4,4},{4,4,7,6}},
    warden={{-6,-5,-3,1},{-3,-5,3,-2},{3,-5,6,1},{-1,0,1,6}},
    skate={{-6,1,-3,4},{-3,-1,3,2},{3,1,6,4},{-5,-5,5,-3}},
    osprey={{-7,-3,-4,4},{4,-3,7,4},{-4,0,4,2},{-1,-5,1,5}},
    mixed={{-6,1,-1,5},{1,1,6,5},{-6,-5,-1,-1},{1,-5,6,-1}},
}
local function rect(a,b,c,d)
    gl.Vertex(a,b) gl.Vertex(c,b) gl.Vertex(c,d) gl.Vertex(a,d)
end

function M.glyph(name,x,y)
    for _,q in ipairs(shapes[name] or shapes.mixed) do
        rect(x+q[1],y+q[2],x+q[3],y+q[4])
    end
end

function M.draw(palette,bg,bright,text)
    gl.BeginEnd(GL.LINES,function()
        for _,g in ipairs(markers) do
            if g.x~=g.ax or g.y~=g.ay then
                local c=palette[g.team]
                gl.Color(c[1],c[2],c[3],.58)
                gl.Vertex(g.ax,g.ay) gl.Vertex(g.x,g.y)
            end
        end
    end)
    gl.BeginEnd(GL.QUADS,function()
        for _,g in ipairs(markers) do
            local n=#g.ids
            local x,y=floor(g.x+.5),floor(g.y+.5)
            local c=palette[g.team]
            local w=n==1 and 10 or 15
            local a=n==1 and x or x-6
            gl.Color(bg[1],bg[2],bg[3],.95)
            rect(x-w-1,y-10,x+w+1,y+10)
            if g.selected then
                gl.Color(1,1,1,1)
                rect(x-w-1,y-10,x+w+1,y+10)
            end
            gl.Color(c[1],c[2],c[3],1)
            rect(x-w,y-9,x+w,y+9)
            gl.Color(bg[1],bg[2],bg[3],1)
            rect(x-w+1,y-8,x+w-1,y+8)
            if g.selected then gl.Color(1,1,1,1) else gl.Color(c[1],c[2],c[3],1) end
            M.glyph(g.mixed and "mixed" or g.name,a,y)
            if g.health<.8 then
                gl.Color(1,.68,.21,1)
                rect(x-w,y-11,x-w+max(2,2*w*g.health),y-9)
            end
        end
    end)
    for _,g in ipairs(markers) do
        local n=#g.ids
        if n>1 then text(n>99 and "99+" or n,g.x+7,g.y,n>99 and 10 or 14,bright,"c") end
    end
end
return M
