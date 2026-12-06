"""The actual three update callbacks discover frames incrementally without rehooks."""
import unittest
from pathlib import Path
def source(rel):return (Path(__file__).resolve().parents[1]/rel).read_text("utf-8-sig")
from lupa.lua51 import LuaRuntime
CASES=[('ElvUI/Modules/Nameplates/Nameplates.lua','local discoveryFrames','function NP:CheckRaidIcon','NP:OnUpdate()'),
 ('ElvUI/Modules/Misc/ChatBubbles.lua','local discoveryFrames','function M:LoadChatBubbles','ChatBubble_OnUpdate(Bubble,.1)')]
def env(case):
    rel,start,end,call=case;s=source(rel);start=start if start in s else ("local function findNewPlate(" if "Nameplates.lua" in rel else "local lastChildern, numChildren = 0, 0");s=s[s.index(start):s.index(end,s.index(start))]
    l=LuaRuntime(unpack_returned_tuples=True)
    l.execute('''Frames={};Hooks=0;Found=0;Snapshots=0;Clock=0
      function debugprofilestop()Clock=Clock+.01;return Clock end
      function add(n)for i=1,n do local f={};Frames[#Frames+1]=f
       f.region={GetObjectType=function()return 'Texture'end,GetTexture=function()return 'plate'end}
       function f:GetRegions()return self.region,self.region,nil,nil,nil,nil,'Name'end
       function f:HookScript()Hooks=Hooks+1 end end end
      WorldFrame={};function WorldGetChildren()Snapshots=Snapshots+1;return unpack(Frames)end
      function WorldGetNumChildren()return #Frames end
      function nameplateShow()Found=Found+1 end;function nameplateHide()end
    ''')
    l.execute('''local lastChildern,numChildren,lastUpdate=0,0,0
      local OVERLAY,BORDER='plate','plate'
      local NP={CreatedPlates={},VisiblePlates={}}
      function NP:OnCreated(f)Found=Found+1;self.CreatedPlates[f]=true end
      local nameplateList={}
      local M={IsChatBubble=function()return true end,SkinBubble=function(_,f)f.isSkinnedElvUI=true;Found=Found+1 end}
      local Private={StartProfileSystem=function()end,StopProfileSystem=function()end}
      local Bubble={lastupdate=0}
      '''+s+'\nfunction step()'+call+' end')
    return l
class DiscoveryTests(unittest.TestCase):
    def test_large_burst_is_bounded_and_each_candidate_is_discovered_once(self):
        for case in CASES:
            with self.subTest(path=case[0]):
                l=env(case);l.execute('''add(1000);step();assert(Found>0 and Found<=128 and Snapshots==1)
                  for n=1,100 do step()end;assert(Found==1000 and Snapshots==1)
                  local hooks=Hooks;for n=1,20 do step()end;assert(Hooks==hooks and Snapshots==1)''')
    def test_children_added_mid_scan_and_reordered_after_removal_are_not_lost_or_rehooked(self):
        for case in CASES:
            with self.subTest(path=case[0]):
                l=env(case);l.execute('''add(500);step();add(5)
                  for n=1,100 do step()end;assert(Found==505 and Snapshots==2)
                  table.remove(Frames,1);table.remove(Frames,1)
                  for n=1,100 do step()end;assert(Found==505)
                  add(2);for n=1,100 do step()end;assert(Found==507 and Snapshots==4)''')
if __name__=='__main__':unittest.main()
