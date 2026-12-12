
-- A real deployment, terrain, factory production and strategic orders.
local original=gadget.GameFrame
local failed=false
local function verify(ok,why)
    if not ok then Spring.Echo("FRONTIER FAILURE",why) failed=true end
end
local total=Spring.GetModOptions().formation=="army" and 500 or 120
function gadget:GameFrame(f)
    if f==1 then
        verify(frontier and Game.mapSizeX==12288,"mode or map")
        for s=0,1 do verify(#teams[s].army==total,"starting force") end
        verify(#cfg.pads>=40,"deposit count")
        Spring.Echo("FRONTIER start",Game.mapName,#cfg.pads,#teams[0].army,#teams[1].army)
        local ids={}
        for _,u in ipairs(teams[0].army) do ids[#ids+1]=u.id end
        self:RecvLuaMsg("stop "..table.concat(ids," "),0)
        for _,u in ipairs(teams[0].army) do verify(u.mode==5,"large selection") end
        self:RecvLuaMsg("capture",0)
        self:RecvLuaMsg("survey 7 9 7 11",0)
        verify(#teams[0].surveys==3 and teams[0].project==7,"survey order or duplicate")
        self:RecvLuaMsg("survey clear",0)
        verify(#teams[0].surveys==0 and not teams[0].project,"survey cancellation")
    end
    original(self,f)
    if f==1200 then
        for s=0,1 do
            local t=teams[s]
            local kinds={}
            for _,site in pairs(t.sites) do kinds[site.kind]=true end
            Spring.Echo("FRONTIER economy",s,t.income,t.power,t.demand,#t.army)
            verify(kinds.generator and kinds.factory and kinds.extractor,"incomplete economy")
            verify(t.score==0 and t.income>24,"income or scoring")
        end
        -- End the fixture through the ordinary Citadel victory path.
        Spring.DestroyUnit(teams[1].hq,false,false)
    elseif f>1200 and winner~=-1 then
        verify(winner==0 and Spring.GetGameRulesParam("reason")==2,"Citadel victory")
        if not failed then Spring.Echo("FRONTIER PASS") end
    elseif f>=1230 then
        verify(false,"match still active after Citadel destruction")
        Spring.GameOver({})
    end
end
