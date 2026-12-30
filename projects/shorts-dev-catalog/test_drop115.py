"""Read-only D12 checks. The tests neither run Unity nor create capture files."""
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
import json
import math
from pathlib import Path
import subprocess
import unittest

import drop115 as drop
from guide115 import font


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


class FourDrops(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [drop.pose(i,t) for i in drop.CUES for t in range(61)]
        cls.package = drop.prepare()

    def test_existing_hourglass_inputs_and_mesh_dimensions(self):
        proof = read(drop.P/'trials/115-pilot-review-v1.json')['evidence']
        self.assertEqual(drop.P,Path(proof['projectRoot']))
        root = drop.P.parents[1]
        check = Path(proof['productionRoot'])/proof['check']
        self.assertEqual(digest(check),proof['checkSha256'])
        old = read(check)
        for asset, expected in old['inputs']['assets'].items():
            self.assertEqual(digest(root/asset),expected)
        prop = Path(old['capture'])/'prop.json'
        self.assertEqual(digest(prop),old['prop'])
        shape = read(prop)
        self.assertEqual(shape,proof['prop'])
        self.assertEqual((shape['vertices'],shape['triangles'],shape['vertical']),(323,188,1))
        # The original prop import is fitted inside x=8..308. Pitch is 8 degrees.
        radius = shape['width']/2
        self.assertLess(radius,150)
        half = shape['height']/2
        self.assertLess(half*math.cos(math.radians(8))+radius*math.sin(math.radians(8)),266)
        unity = root/'unity/VideoEditing'
        self.assertEqual((unity/self.package['settings'].strip()).stem+'_LOD0',shape['mesh'])
        self.assertEqual(digest(unity/'Assets/Editor/DevSpatial.shader'),old['inputs']['shader'])
        self.assertEqual(digest(unity/'Assets/Editor/Hourglass115.cs'),digest(drop.P/'Hourglass115.cs.txt'))
        # Cross-check the lower cameras against the old D10 Unity trace summary.
        prior = next(r['boards'][1:] for r in old['checks'] if r['pose']['view']==10)
        for ref, new in zip(prior,drop.expected(self.rows[0])[1:],strict=True):
            self.assertEqual(ref['gate'],new['gate'])
            self.assertEqual(ref['grain'],[new['columns'][0],new['rows'][0]])

    def test_trial_scope_and_readable_labels(self):
        rows = [json.loads(x) for x in self.package['score'].splitlines()]
        self.assertEqual(rows,list(drop.pilot()))
        self.assertEqual(len(rows),self.package['count'])
        self.assertEqual([(r['id'],r['tick']) for r in rows],sorted({(r['id'],r['tick']) for r in rows}))
        self.assertEqual({r['turn'] for r in rows if not r['phase']},set(range(9)))
        self.assertIn(drop.pose(13,11),rows)
        self.assertIn(drop.pose(13,12),rows)
        for args in ((11,0),(16,0),(12,-1),(13,61),(14,1.0),(15,True)):
            self.assertRaises(ValueError,drop.pose,*args)
        for lang in ('en','ko'):
            # Labels occupy the empty strips above each half, not the cells.
            labels = {drop.captions(s,lang) for s in self.rows}
            for a,b,c in labels:
                self.assertLess(font(39).getlength(a),860)
                for label in (b,c):
                    self.assertLess(font(38).getlength(label),395)
        self.assertEqual(drop.captions(self.rows[-1])[1:],('모래   바닥에 3개','물   바닥에 4개'))
        self.assertRaises(ValueError,drop.captions,rows[0],'unknown')

    def test_start_gate_turns_and_seek(self):
        sample = drop.expected(self.rows[0])
        for t in range(13):
            row = drop.pose(13,t)
            self.assertEqual(row['door']==1,t==12)
            for b in drop.expected(row):
                self.assertEqual(b['cells'],[40,31,22,13])
                self.assertEqual(b['y'],[4,3,2,1])
                self.assertEqual(b['open'],t==12)
        self.assertEqual(sample[1:],drop.expected(drop.pose(13,0))[1:])
        for i in (12,13,14):
            self.assertEqual(drop.expected(drop.pose(i,60))[1:],drop.expected(drop.pose(i+1,0))[1:])
        for j in range(1,6):
            _,sand,water = drop.expected(drop.pose(13,12+9*j))
            self.assertEqual(sand['cells'],water['cells'])
            self.assertEqual(sand['cells'],[c+9*j for c in (40,31,22,13)])
        for j,counts in enumerate(((1,1),(2,2),(3,3),(3,4))):
            _,sand,water = drop.expected(drop.pose(14,j*16))
            self.assertEqual((sand['floorCount'],water['floorCount']),counts)
        _,sand,water = drop.expected(drop.pose(14,60))
        self.assertEqual(sand['cells'],[85,84,86,76])
        self.assertEqual(water['cells'],[82,83,84,85])
        self.assertEqual(drop.expected(drop.pose(13,0))[2]['cells'],[40,31,22,13])

    def test_all_poses_clear_cells_and_cameras(self):
        for row in self.rows:
            top,left,right = drop.expected(row)
            target = right if row['id'] in (13,15) else left
            for key in ('water','cells','x','y','floorCount'):
                self.assertEqual(top[key],target[key])
            for b in (top,left,right):
                # Sand and drop profiles both fit within a 0.5 cell half box.
                points = list(zip(b['x'],b['y'],strict=True))
                for p,q in combinations(points,2):
                    self.assertGreaterEqual(max(abs(p[0]-q[0]),abs(p[1]-q[1])),1-1e-6)
                walls = drop.lab.WALLS-{drop.lab.GATE} if b['open'] else drop.lab.WALLS
                for x,y in points:
                    self.assertGreaterEqual(min(max(abs(x-u),abs(y-v)) for u,v in walls),1-1e-6)
                half = b['scale']/2
                diameter = b['scale']*.9*.8*375/1080
                self.assertGreaterEqual(diameter,20 if b['detail'] else 11)
                for x,y in zip(b['columns'],b['rows'],strict=True):
                    self.assertGreater(x-half,360 if b['detail'] else 0)
                    self.assertLess(x+half,1080)
                    self.assertGreater(y-half,0)
                    self.assertLess(y+half,540)
                if b['detail']:
                    for x,y in (b['drawer'],b['gate']):
                        self.assertGreater(x-half,308)
                        self.assertGreater(y-half,0)
                        self.assertLess(y+half,540)
                else:
                    cx,cy = b['gate']
                    self.assertGreater(cx-9*half,0)
                    self.assertLess(cx+9*half,1080)
                    self.assertGreater(cy-11*half,0)
                    self.assertLess(cy+11*half,540)
            self.assertLess(left['gate'][0]+4.5*left['scale'],right['gate'][0]-4.5*right['scale'])

    def test_mock_trace_fails_wrong_material_or_stale_data(self):
        row = drop.pose(14,24)
        trace = dict(frame=22,pose=row,boards=drop.expected(row))
        drop.match(row,22,trace)
        self.assertRaises(ValueError,drop.match,row,23,trace)
        for key,bad in [('water',True),('cells',[85,84,86,76]),('columns',[1,2,3,4]),('floorCount',3)]:
            wrong = deepcopy(trace)
            wrong['boards'][1][key] = bad
            self.assertRaises(ValueError,drop.match,row,22,wrong)
        self.assertRaises(ValueError,drop.expected,dict(row,turn=7))

    def test_native_template_binds_only_the_new_clock(self):
        cs = self.package['source']
        for token in ('DROP115_KEY','/drop115-','class Drop115','Hourglass115.Solid(',
                      'LoadHourglass(folder)','FileMode.CreateNew','Draw(s,frame)'):
            self.assertIn(token,cs)
        for token in ('SAND115_KEY','/sand115-','Hourglass115.Evaluate','// CAPTURE_LOOP','// DRAW_HELPERS'):
            self.assertNotIn(token,cs)

    def test_native_grid_replay_and_unity_compiler_diagnostics(self):
        # Run only Step and Solid, without Unity. Check the full capture class
        # against the installed metadata. No editor, driver or output files.
        probe = r"""
$ErrorActionPreference = 'Stop'
$source = [Console]::In.ReadToEnd()
$model = Get-Content 'Hourglass115.cs.txt' -Raw -Encoding utf8
# Only run integer cell logic in memory. No Unity callbacks or references.
$lo = $model.IndexOf('const int Start=')
$constants = $model.Substring($lo, $model.IndexOf(';',$lo)-$lo+1)
$lo = $model.IndexOf('public static bool Solid(')
$solid = $model.Substring($lo, $model.IndexOf('void Around(', $lo)-$lo)
$lo = $source.IndexOf('static readonly int[] Down=')
$step = $source.Substring($lo, $source.IndexOf('static Panel Replay(', $lo)-$lo)
$lo = $source.IndexOf('int[] cells={')
$init = $source.Substring($lo, $source.IndexOf(';',$lo)-$lo+1)
Add-Type -TypeDefinition @"
using System;
public static class Hourglass115 { $constants $solid }
public static class DropTest115 {
    $step
    public static int[] After(bool water, int turns) {
        $init
        for(int i=0;i<turns;i++) Step(cells,water);
        return cells;
    }
}
"@
foreach($water in @($false,$true)){
    foreach($turn in 0..8){
        [DropTest115]::After($water,$turn) -join ','
    }
}
Add-Type -Path "$PSHOME/Microsoft.CodeAnalysis.dll"
Add-Type -Path "$PSHOME/Microsoft.CodeAnalysis.CSharp.dll"
$root = 'C:/Program Files/Unity/Hub/Editor/6000.6.0f1/Editor/Data'
$libs = @("$root/NetStandard/ref/2.1.0/netstandard.dll")
$libs += @('UnityEngine.CoreModule', 'UnityEditor.CoreModule', 'UnityEngine.ImageConversionModule', 'UnityEngine.JSONSerializeModule') | ForEach-Object {"$root/Managed/UnityEngine/$_.dll"}
$refs = [Microsoft.CodeAnalysis.MetadataReference[]] @($libs | ForEach-Object {[Microsoft.CodeAnalysis.MetadataReference]::CreateFromFile($_)})
$main = [Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree]::ParseText($source)
$model = [Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree]::ParseText($model)
$options = [Microsoft.CodeAnalysis.CSharp.CSharpCompilationOptions]::new([Microsoft.CodeAnalysis.OutputKind]::DynamicallyLinkedLibrary)
$code = [Microsoft.CodeAnalysis.CSharp.CSharpCompilation]::Create('D12',[Microsoft.CodeAnalysis.SyntaxTree[]] @($model,$main),$refs,$options)
$issues = @($code.GetDiagnostics() | Where-Object Severity -eq Error)
if($issues.Count) { $issues | Select-Object -First 5 | ForEach-Object { $_.ToString() }; exit 1 }
Write-Output "Roslyn D12 OK"
"""
        result = subprocess.run(['pwsh','-NoProfile','-NonInteractive','-Command',probe],
                                cwd=drop.P, input=self.package['source'], text=True,
                                creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True,
                                timeout=40)
        self.assertEqual(result.returncode,0,result.stderr+result.stdout)
        outputs = result.stdout.splitlines()
        self.assertEqual(outputs[-1],'Roslyn D12 OK')
        self.assertEqual(outputs[:-1],[','.join(str(x+9*y) for x,y in cells)
                                      for k in drop.KINDS for cells in drop.STATES[k]])


if __name__=='__main__':
    unittest.main()
