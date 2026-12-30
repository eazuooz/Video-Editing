"""No model startup or production media required."""
import copy
import unittest

from revised_voice import digest, validate
import prep115
import revised_readback as reader


class RevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.draft = prep115.document(prep115.LESSON)[0]
        cls.doc = {'n':115, 'scenes': prep115.paragraphs(cls.draft)}

    def test_match(self):
        validate(115,self.doc,self.draft['lines'])
        with self.assertRaises(ValueError):
            validate(116,self.doc,self.draft['lines'])

    def test_missing_line_or_changed_pronunciation(self):
        for key in ['order','text','shot','en','duplicate']:
            data=copy.deepcopy(self.doc)
            scenes=data['scenes']
            if key=='en':
                scenes[1]['cues'][0]['en']='Something else.'
            elif key=='order':
                scenes[0],scenes[1]=scenes[1],scenes[0]
            elif key=='duplicate':
                scenes[1]=scenes[0]
            else:
                scenes[-1][key]+='변경'
            self.assertNotEqual(digest(data),digest(self.doc))
            with self.assertRaises(ValueError):
                validate(115,data,self.draft['lines'])

    def test_whole_word_edges(self):
        scene={'text':'모래 네 알.', 'shot':'D12','cues':[{'id':1,'ko':'모래'},{'id':2,'ko':'네 알.'}]}
        raw={'text':'모래 네 알.', 'words':[{'text':'모래','timestamp':[0,.32]},
             {'text':'네 알','timestamp':[.40,.78]}]}
        cues,_=reader.align(scene,raw,24000)
        self.assertEqual([cues[0]['end48'],cues[1]['start48']],[15360,19200])
        for words in ([{'text':'모래 네 알','timestamp':[0,.78]}],
                      [raw['words'][0],{'text':'네 알','timestamp':[.32,.32]}],
                      [raw['words'][0],{'text':'네 알','timestamp':[.28,.80]}]):
            with self.assertRaises(ValueError):
                reader.align(scene,dict(raw,words=words),24000)


if __name__=='__main__':
    unittest.main()
