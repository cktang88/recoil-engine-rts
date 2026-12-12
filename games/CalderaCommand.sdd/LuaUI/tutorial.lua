-- The lesson observes the normal HUD and synced simulation. A click on an
-- unaffordable card or blocked site never counts as successful construction.
local S=Spring
local lesson={}
local step,small,ui,goal,anchor
local titles={"Select a scout","Find Relay A","Send your scout","Return to base",
  "Earn more alloy","Power the base","Build a factory","Select the factory",
  "Train a unit","Command the fleet"}
local kinds={"extractor","generator","factory"}
local benefits={"Extractors add 6 alloy per second.","A generator supplies 6 power.","A factory adds a production queue."}

local function site(kind)
  for i,p in ipairs(ui.cfg.pads) do
    if p.kind==kind and ui.rule("pad"..i,-1)>=0 then return i end
  end
end

local function scout()
  local id=S.GetTeamUnitsByDefs(0,UnitDefNames.wisp.id)[1]
  if id then return S.GetUnitViewPosition(id,true) end
end

local function show()
  local node=ui.cfg.nodes[1]
  if step==1 then
    local x,_,z=scout()
    if x then ui.center(x,z+60,620) end
  elseif step<=3 then
    ui.center(node[1],node[2],960)
  elseif step==4 or step==10 then
    ui.center(ui.cfg.bases[0][1],ui.cfg.bases[0][2],1080)
  elseif step<=9 then
    -- Leave space above the factory for its clickable label and to
    -- the right for the lesson card, even on narrow displays.
    local i=site("factory")
    local pad=ui.cfg.pads[i or 2]
    ui.center(pad.x+(i and 0 or 104),pad.z+40,790)
  end
end

local function enter(i)
  step,goal,anchor=i,nil,nil
  if i==1 or i==5 then show() end
  S.Echo("CALDERA tutorial",i,titles[i] or "complete")
end
function lesson.start(context)
  ui,small=context,false
  enter(1)
end
function lesson.stop()
  step,ui,goal,anchor=nil,nil,nil,nil
end

-- HUD anchors are the very same rectangles used for interaction.
function lesson.target(name,x,y,w,h)
  if goal==name then anchor={x,y,w,h} end
end

local function groundSelected(selection)
  for _,id in ipairs(selection) do
    if S.GetUnitDefID(id)~=UnitDefNames.arc.id then return true end
  end
  return false
end

local function near(cam,p)
  return (cam.x-p[1])^2+(cam.z-p[2])^2<180^2
end
function lesson.update(selection,cam,line,placement)
  if not step or step>#titles then return end
  local done=false
  if step==1 then done=groundSelected(selection)
  elseif step==2 then done=near(cam,ui.cfg.nodes[1])
  elseif step==3 then done=ui.rule("trainingMoved")==1
  elseif step==4 then done=near(cam,ui.cfg.bases[0])
  elseif step<=7 then done=site(kinds[step-4])
  elseif step==8 then done=line>0
  elseif step==9 then done=ui.rule("trainingQueued")==1
  elseif step==10 then done=ui.rule("doctrine")==1 end
  if done then
    ui.sound("click")
    enter(step+1)
  end
  goal=nil
  if step==2 then goal="relay"
  elseif step==3 and not groundSelected(selection) then goal="wisp"
  elseif step==4 then goal="home"
  elseif step>=5 and step<=7 then
    local kind=kinds[step-4]
    goal=placement==kind and "pad"..(step-4) or kind
  elseif step==8 or (step==9 and line==0) then goal="line"
  elseif step==9 then goal="card"
  elseif step==10 and #selection==0 then goal="secure" end
end

local function instructions(selection,line,placement)
  if step==1 then
    return "Left-click the marked Wisp. You can also",
           "drag a box around several blue units.","No time limit. The rival will wait."
  elseif step==2 then
    return "Left-click A at the top of the screen",
           "to move the camera to that relay.","Pan with WASD. Scroll to zoom."
  elseif step==3 then
    if not groundSelected(selection) then
      return "Open Core and right-click the Wisp card",
             "to select your scout again.","The Arc gunship cannot capture relays."
    end
    return "Right-click inside the marked circle.",
           "Leave a ground unit there to turn A blue.","Right-drag to arrange a squad in a line."
  elseif step==4 then
    return "Press SPACE or click your alloy total",
           "at the top left to return to your base.","Your orders continue while you look away."
  elseif step<=7 then
    local kind=kinds[step-4]
    local cost=ui.cfg.industry[kind].cost
    local action=placement==kind and "Now left-click the gold + on the ground."
      or "Click "..ui.cfg.industry[kind].label.." on the bottom bar."
    return action,benefits[step-4],cost.." alloy    /    "..ui.cfg.industry[kind].seconds.." seconds to build"
  elseif step==8 or (step==9 and line==0) then
    local i=site("factory")
    if not i then return "Build a factory on a gold site first.","Choose Factory at the bottom of the screen.","You can skip this step to keep practicing." end
    local progress=S.GetUnitRulesParam(ui.rule("pad"..i),"built") or 0
    if progress<1 then
      return "Wait for the factory to finish building.",
             "Then click its label or the Citadel bar.",
             "Construction    /    "..math.floor(progress*100).."%"
    end
    return "Click the factory or click the Citadel bar",
           "above the unit cards to switch queues.","Each building runs its own queue."
  elseif step==9 then
    if ui.rule("count0")+ui.rule("queued0")>=ui.cfg.limit then
      return "Fleet at capacity. Cancel a queued unit",
             "or skip to fleet orders.","Click a queue slot for a full refund."
    end
    return "Left-click any unit card at the bottom",
           "right to spend alloy and start training.","Auto is off in practice. Use it in a match."
  elseif step==10 then
    if #selection>0 then
      return "Press X to clear your selection so the",
             "next order applies to the entire fleet.","With a squad selected, only it gets orders."
    end
    return "Click Secure or press 1. Your fleet will",
           "split up and capture relays on its own.","Right-click a top badge to set a priority."
  end
  return "In a match, hold three relays to score.",
         "Reach 480 points or destroy the Citadel.","Press H anytime for the field guide."
end

local function brackets(x,y,w,h,t)
  local box,gold=ui.box,ui.gold
  local pulse=.82+.18*math.sin(4*t)
  for _,dx in ipairs({0,w}) do
    for _,dy in ipairs({0,h}) do
      local a,b=x+dx,y+dy
      box(a-(dx==0 and 0 or 12),b-1,12,3,gold,pulse)
      box(a-1,b-(dy==0 and 0 or 12),3,12,gold,pulse)
    end
  end
end

function lesson.draw(W,H,scale,clock,selection,line,placement)
  if not step then return end
  local button,box,text=ui.button,ui.box,ui.text
  local width=386
  local x,y=W-width-18,H-316
  if small then
    button(W-232,H-115,214,38,"RETURN TO TUTORIAL",function() small=false end,true)
    return
  end
  if step==1 or (step==3 and goal~="wisp") then
    local a,b,c
    if step==1 then a,b,c=scout() else
      a,c=unpack(ui.cfg.nodes[1])
      b=S.GetGroundHeight(a,c)
    end
    if a then
      local px,py,d=S.WorldToScreenCoords(a,b,c)
      px,py=px/scale,py/scale
      if d>0 and d<1 and px>32 and px<W-32 and py>305 and py<H-106 then
        brackets(px-29,py-29,58,58,clock)
      end
    end
  elseif anchor then
    brackets(anchor[1]-3,anchor[2]-3,anchor[3]+6,anchor[4]+6,clock)
  end
  anchor=nil
  local done=step>#titles
  local a,b,tip=instructions(selection,line,placement)
  ui.hit(x,y,width,236,function() end)
  ui.panel(x,y,width,236)
  for i=1,#titles do
    box(x+(i-1)*39,y+232,35,4,i<step and ui.cyan or i==step and ui.gold or ui.steel)
  end
  text(done and "PRACTICE COMPLETE" or string.format("TUTORIAL    /    %02d OF %02d",step,#titles),x+18,y+208,17,ui.cyan)
  if step>=4 then
    local held=ui.rule("owner1",-1)==0
    text(held and "A   SECURED" or "A    "..ui.rule("capture1").."%",x+width-18,y+208,16,held and ui.cyan or ui.gold,"r")
  end
  text(titles[step] or "Ready to deploy",x+18,y+173,30,ui.bright)
  text(a,x+18,y+137,20,ui.bright,nil,true)
  text(b,x+18,y+113,20,ui.bright,nil,true)
  text(tip,x+18,y+78,17,ui.dim,nil,true)
  if done then
    button(x+16,y+14,170,39,"KEEP PRACTICING",function() small=true end)
    button(x+194,y+14,176,39,"DEPLOYMENT",ui.leave,true)
  else
    button(x+16,y+14,119,39,"SHOW ME",show,true)
    button(x+142,y+14,90,39,"SKIP",function() enter(step+1) end)
    button(x+239,y+14,131,39,"END LESSON",ui.leave)
  end
end
return lesson
