"""CPU-only checks of the original four-lens background model."""
import json
import unittest

import tiles141 as tiles


class SignalPanel(unittest.TestCase):
    def test_single_bit_order(self):
        # One-hot pixels verify ordering without using the decoder as oracle.
        for bit in (0,1):
            for cell in range(64):
                indices=[0]*64
                indices[cell]=1<<bit
                expected=bytearray(16)
                expected[8*bit+cell//8]=128>>(cell%8)
                self.assertEqual(tiles.pack_tile(indices),bytes(expected))
                self.assertEqual(tiles.unpack_tile(bytes(expected)),indices)
        self.assertEqual(tiles.pack_tile([3]*64),b'\xff'*16)

    def test_bit_reveal(self):
        pattern=tiles.PATTERNS[0]
        self.assertEqual((pattern[2],pattern[10]),(0b00100111,0b00011111))
        for k in (0,3,4,31,32,33,63,64,65):
            s=tiles.frame('planes',k)
            r=s['reveal']
            self.assertEqual(r['bytesShown'],min(16,k//4))
            self.assertEqual(sum(n>=0 for n in r['low']),8*min(k//4,8))
            self.assertEqual(sum(n>=0 for n in r['high']),8*max(0,k//4-8))
            self.assertEqual(sum(n>=0 for n in r['combined']),8*max(0,k//4-8))
        self.assertEqual(r['combined'][16:24],[0,0,1,2,2,3,3,3])
        self.assertEqual(r['combined'],tiles.unpack_tile(pattern))

    def test_all_attribute_bytes(self):
        self.assertEqual(tiles.attribute((0,1,2,3)),0xe4)
        for byte in range(256):
            a,b,c,d=[(byte>>k)&3 for k in (0,2,4,6)]
            expected=[a,a,b,b]*2+[c,c,d,d]*2
            self.assertEqual([tiles.selector(byte,t) for t in range(16)],expected)
            self.assertEqual(tiles.from_tiles(expected),byte)
        single=tiles.frame('paint',180)['choices']
        single[2]=2
        with self.assertRaises(ValueError):
            tiles.from_tiles(single)

    def test_real_indices_and_codes(self):
        self.assertEqual(len(set(tiles.PATTERNS)),4)
        self.assertEqual(len(set(tiles.DISPLAY.values())),13)
        bank,names=tiles.build()
        self.assertEqual(names,bytes([0,1,0,1,2,3,2,3]*2))
        p=tiles.read_panel(bank,names,0xe4)
        for y in range(32):
            for x in range(32):
                n=int(tiles.LENS[y%16][x%16])
                q=x//16+2*(y//16)
                self.assertEqual(p['indices'][y*32+x],n)
                self.assertEqual(p['colors'][y*32+x],tiles.TABLE[q*4+n] if n else 15)
        # The fillers at palette positions 4, 8 and 12 cannot recolour zero.
        alt=bytearray(tiles.TABLE)
        alt[4::4]=bytes([0x01,0x02,0x03])
        self.assertEqual(tiles.read_panel(bank,names,0xe4,bytes(alt)),p)
        alt[0]=0x11
        new=tiles.read_panel(bank,names,0xe4,bytes(alt))
        changed=[i for i,pair in enumerate(zip(p['colors'],new['colors'])) if pair[0]!=pair[1]]
        self.assertEqual(changed,[i for i,v in enumerate(p['indices']) if not v])
        self.assertEqual(len(changed),4*48)

    def test_reuse_and_explicit_costs(self):
        a=tiles.frame('share',0)
        self.assertEqual(len(a['bank']),256)
        for tick,n in ((0,16),(59,16),(60,12),(119,12),(120,8),(179,8),(180,4)):
            s=tiles.frame('share',tick)
            self.assertEqual(s['colors'],a['colors'])
            self.assertEqual(s['indices'],a['indices'])
            self.assertEqual(set(s['names']),set(range(n)))
            self.assertEqual(len(s['bank']),16*n)
            c=s['cost']
            self.assertEqual(c['patternBytes'],16*n)
            self.assertEqual((c['nameBytes'],c['attributeBytes'],c['paletteBytes']),(16,1,16))
            self.assertEqual(c['localBytes'],16*n+33)
            self.assertEqual(c['freeSlots']+n,256)
        self.assertEqual(a['cost']['localBytes']-s['cost']['localBytes'],192)
        self.assertEqual(s['cost']['localBytes'],97)

    def test_palette_only(self):
        start=tiles.frame('paint',0)
        for cycle,byte in enumerate((0,4,36,228)):
            s=tiles.frame('paint',60*cycle)
            for key in ('names','bank','indices','palette'):
                self.assertEqual(s[key],start[key])
            self.assertEqual(s['attr'],byte)
            self.assertEqual(s['cost']['selectedPaletteEntries'],4+3*cycle)
            self.assertEqual(s['cost']['paletteBytes'],16)
            self.assertEqual(s['change']['colors'],208*cycle)
            self.assertEqual(s['change']['indices'],0)
        self.assertEqual(s['overlap'],dict(equalIndices=256,equalColors=48))

    def test_unwanted_neighbours(self):
        before,after=[tiles.frame('spill',k) for k in (59,60)]
        self.assertEqual(before['attr']^after['attr'],0x0c)
        self.assertEqual(before['change']['colors'],0)
        self.assertEqual(after['change']['perTile'],[0,0,52,52,0,0,52,52]+[0]*8)
        self.assertEqual(after['change']['indices'],0)
        self.assertEqual(after['bank'],before['bank'])
        self.assertEqual(after['names'],before['names'])
        self.assertEqual(after['palette'],before['palette'])
        self.assertEqual(after['change']['colors']-after['change']['perTile'][2],156)

    def test_new_pattern_is_not_a_new_palette(self):
        initial=tiles.frame('stamp',59)
        shared=tiles.frame('stamp',60)
        copy=tiles.frame('isolate',60)
        self.assertEqual(initial['names'],shared['names'])
        self.assertEqual(initial['attr'],copy['attr'])
        self.assertEqual(initial['palette'],copy['palette'])
        self.assertEqual(initial['bank'],copy['bank'][:64])
        self.assertEqual(shared['bank'][:16],copy['bank'][64:])
        self.assertEqual(copy['cost']['patternBytes'],80)
        self.assertEqual(copy['names'][2],4)
        self.assertEqual(shared['change']['colors'],16)
        self.assertEqual(copy['change']['pixels'],[32*y+x for y in (5,6) for x in (21,22)])
        for i in copy['change']['pixels']:
            self.assertEqual((initial['indices'][i],copy['indices'][i]),(2,3))
            self.assertEqual(copy['colors'][i],tiles.TABLE[7])

    def test_overlay_and_frame_independence(self):
        states=[tiles.frame('align',k) for k in range(61)]
        self.assertEqual(states[0]['plate'],[16,0,0])
        self.assertEqual(states[30]['plate'],[8,3,0])
        self.assertEqual(states[-1]['plate'],[0,0,0])
        self.assertTrue(all(s['aligned']==(s['tick']==60) for s in states))
        self.assertTrue(all(a['plate'][0]>b['plate'][0] for a,b in zip(states,states[1:])))
        self.assertTrue(all(s['change']['colors']==0 for s in states))
        states[0]['palette'][0]=1
        states[0]['bank'].clear()
        self.assertEqual(tiles.frame('align',0)['bank'],states[-1]['bank'])
        self.assertEqual(tiles.frame('align',0)['palette'],states[-1]['palette'])

    def test_bounds(self):
        bank,names=tiles.build()
        for value in (False,2.5,-1,4):
            with self.assertRaises(ValueError):
                tiles.pack_tile([value]*64)
            with self.assertRaises(ValueError):
                tiles.attribute([value]*4)
        for bad in (b'',bank[:15],bank*65):
            with self.assertRaises(ValueError):
                tiles.read_panel(bad,names,0)
        for f,args in ((tiles.pack_tile,([0]*65,)),(tiles.unpack_tile,(bank,)),
                       (tiles.from_tiles,([0]*4,)),(tiles.attribute,([0]*16,)),
                       (tiles.selector,(256,0)),(tiles.selector,(0,16)),
                       (tiles.frame,('other',0)),(tiles.frame,('align',False)),
                       (tiles.frame,('paint',181)),(tiles.frame,('paint',-1)),
                       (tiles.frame,('paint',3.5)),(tiles.build,(0,)),(tiles.build,(5,)),
                       (tiles.read_panel,(bank,bytes([4])*16,0)),
                       (tiles.read_panel,(bank,names,0,bytes([64])*16))):
            with self.assertRaises(ValueError):
                f(*args)

    def test_stable_json(self):
        r=tiles.report()
        self.assertEqual(json.loads(json.dumps(r,allow_nan=False)),tiles.report())
        self.assertEqual((r['patternBytesSaved'],r['slotsSaved']),(192,12))
        self.assertEqual(r['paletteCost']['selectedEntries'],[4,7,10,13])
        self.assertEqual(r['paletteCost']['extraPatternBytes'],0)
        self.assertFalse(r['gameInternals'] or r['measuredPerformance'])
        for case in r['cases']:
            s=tiles.frame(case,r['end'])
            self.assertEqual(json.loads(json.dumps(s,allow_nan=False)),s)


if __name__=='__main__':
    unittest.main()
