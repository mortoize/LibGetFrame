"""Actual frozen WotLK library, LibStub and CallbackHandler; synthetic frame host."""
from pathlib import Path
import os
import unittest
import zipfile
from lupa.lua51 import LuaRuntime

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "WeakAuras/Libs/LibGetFrame-1.0/"


def source(name):
    archive = os.environ.get("LIBGETFRAME_TEST_ARCHIVE")
    if archive:
        with zipfile.ZipFile(archive) as z:
            return z.read(PREFIX + name).decode("utf-8-sig")
    return (ROOT / "Source" / PREFIX / name).read_text("utf-8-sig")


def fixture():
    v = LuaRuntime(unpack_returned_tuples=True, max_memory=128 * 1024 * 1024)
    v.execute('''
      Frames={};Calls={};Errors={};Clock=0;tinsert=table.insert;strmatch=string.match
      function CopyTable(t)local r={};for k,x in pairs(t)do r[k]=type(x)=='table'and CopyTable(x)or x end;return r end
      function wipe(t)for k in pairs(t)do t[k]=nil end end
      function debugprofilestop()Clock=Clock+1;return Clock end
      function geterrorhandler()return function(e)Errors[#Errors+1]=e end end
      GetPlayerInfoByGUID=function()end;UnitExists=function()return true end
      UnitIsUnit=function(a,b)return a==b end
      SecureButton_GetUnit=function(f)return f.unit end;IsAddOnLoaded=function()return false end
      GetNumRaidMembers=function()return 0 end;GetNumPartyMembers=function()return 0 end
      local m={}
      function m:Hide()self.shown=false end;function m:Show()self.shown=true end
      function m:IsShown()return self.shown end
      function m:SetScript(k,x)self.scripts[k]=x end;function m:RegisterEvent()end
      function m:GetObjectType()if self.broken then error('controlled frame-read failure')end;return self.kind or 'Frame'end
      function m:GetChildren()return unpack(self.children or {})end
      function m:GetName()return self.name end;function m:GetParent()return self.parent end
      function m:IsVisible()return self.visible~=false end
      function CreateFrame(kind,name,parent)
        local f=setmetatable({kind=kind,name=name,parent=parent,scripts={},children={}},{__index=m})
        Frames[#Frames+1]=f;return f
      end
      UIParent=CreateFrame('Frame','UIParent')
      function button(name,unit,parent)local f=CreateFrame('Button',name,parent);f.unit=unit;return f end
      function tick()for _,f in ipairs(Frames)do if f.shown and f.scripts.OnUpdate then f.scripts.OnUpdate(f,.02)end end end
      function finish()
        local peak=collectgarbage('count')
        for i=1,20000 do tick();peak=math.max(peak,collectgarbage('count'))
          local busy=false;for _,f in ipairs(Frames)do if f.shown and f.scripts.OnUpdate then busy=true end end
          if not busy then return peak end
        end
        error('scan did not finish')
      end
    ''')
    for name in ["LibStub/LibStub.lua", "CallbackHandler-1.0/CallbackHandler-1.0.lua", "LibGetFrame-1.0.lua"]:
        v.execute(source(name))
    v.execute('''
      Lib=LibStub('LibGetFrame-1.0')
      for _,event in ipairs({'GETFRAME_REFRESH','FRAME_UNIT_ADDED','FRAME_UNIT_UPDATE','FRAME_UNIT_REMOVED'})do
        Lib.RegisterCallback('test',event,function(e,f,u)Calls[#Calls+1]=e..':'..(f and f.name or '')..':'..(u or '')end)
      end
      function names()return table.concat(Calls,'|')end
    ''')
    return v


class ScanFramesTests(unittest.TestCase):
    def test_wide_siblings_finish_with_bounded_retained_stack(self):
        v = fixture()
        extra, calls, errors = v.execute('''
          for i=1,5000 do UIParent.children[i]=CreateFrame('Frame','F'..i)end
          collectgarbage('collect');local baseline=collectgarbage('count')
          Lib.ScanForUnitFrames();local peak=finish()
          return peak-baseline,names(),#Errors
        ''')
        self.assertLess(extra, 2048)
        self.assertEqual("GETFRAME_REFRESH::", calls)
        self.assertEqual(0, errors)

    def test_failed_scan_does_not_publish_partial_cache_or_false_removals(self):
        v = fixture()
        result = v.execute('''
          Old=button('Old','raid1');UIParent.children={Old};Lib.ScanForUnitFrames();finish();Calls={}
          New=button('New','raid2');Bad=CreateFrame('Frame','Bad');Bad.broken=true
          UIParent.children={New,Bad};Lib.ScanForUnitFrames();finish()
          return Lib.GetUnitFrame('raid1')==Old,Lib.GetUnitFrame('raid2')==nil,names(),#Errors
        ''')
        self.assertEqual((True, True, "", 1), result)

    def test_next_successful_scan_recovers_and_emits_actual_diff(self):
        v = fixture()
        result = v.execute('''
          Old=button('Old','raid1');UIParent.children={Old};Lib.ScanForUnitFrames();finish();Calls={}
          New=button('New','raid2');Bad=CreateFrame('Frame','Bad');Bad.broken=true
          UIParent.children={New,Bad};Lib.ScanForUnitFrames();finish();local failed=names();Calls={}
          Bad.broken=false;Lib.ScanForUnitFrames();finish()
          return failed,Lib.GetUnitFrame('raid1')==nil,Lib.GetUnitFrame('raid2')==New,names(),#Errors
        ''')
        self.assertEqual(("", True, True,
                          "GETFRAME_REFRESH::|FRAME_UNIT_ADDED:New:raid2|FRAME_UNIT_REMOVED:Old:raid1", 1), result)

    def test_depth_limit_does_not_skip_later_sibling(self):
        v = fixture()
        self.assertEqual((True, True, True, 0), v.execute('''
          local p=UIParent
          for i=1,51 do local f=button('Depth'..i,'deep'..i,p);p.children={f};p=f end
          Later=button('Later','raid2');UIParent.children[2]=Later
          Lib.ScanForUnitFrames();finish()
          return Lib.GetUnitFrame('deep49')~=nil,Lib.GetUnitFrame('deep50')==nil,
            Lib.GetUnitFrame('raid2')==Later,#Errors
        '''))

    def test_hidden_and_unitless_buttons_are_excluded(self):
        v = fixture()
        self.assertEqual((True, True, True), v.execute('''
          Hidden=button('Hidden','raid1');Hidden.visible=false;NoUnit=button('NoUnit')
          Good=button('Good','raid2');UIParent.children={Hidden,NoUnit,Good}
          Lib.ScanForUnitFrames();finish()
          return Lib.GetUnitFrame('raid1')==nil,Lib.GetUnitFrame('raid2')==Good,#Errors==0
        '''))

    def test_empty_scan_and_queued_rescan_finish_once_each(self):
        v = fixture()
        self.assertEqual("GETFRAME_REFRESH::|GETFRAME_REFRESH::", v.execute('''
          Lib.ScanForUnitFrames();Lib.ScanForUnitFrames();Lib.ScanForUnitFrames();finish();return names()
        '''))


if __name__ == "__main__":
    unittest.main()
