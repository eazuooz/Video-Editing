"""Offline only. No downloader, guard, ffprobe, media files or pilot entry points."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import media_recovery113 as media
from series import D, sha, store


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leads = {key: media.local(key) for key in media.ROUTES}

    def fresh(self, route):
        lead = self.leads[route]
        _, _, fmt, fps, size = media.ROUTES[route]
        info = {k:lead[k] for k in ('id','title','duration','license','description')}
        return dict(info, channel_url=lead['channel'], uploader=lead['author'],
            webpage_url=lead['url'], availability='public', format_id=fmt,
            vcodec='avc1.64002A', ext='mp4', acodec='none', fps=fps, protocol='https',
            width=1920, height=1080, filesize=size)

    def test_pinned_leads_and_credit_chain(self):
        self.assertEqual(set(self.leads), {'113','113-alt','115'})
        self.assertNotEqual(self.leads['113']['id'], self.leads['113-alt']['id'])
        self.assertEqual(self.leads['113']['channel'], self.leads['113-alt']['channel'])
        self.assertEqual(self.leads['115']['author'], 'Tuna-ram-games')
        self.assertIn('The Powder Toy', self.leads['115']['title'])
        self.assertFalse(media.UPSTREAM['independentlyVerified'])
        self.assertTrue(media.origin(self.leads['115']['description']))
        self.assertFalse(media.origin('License: Creative Commons Attribution (CC-BY)'))

    def test_refresh_refuses_private_changed_or_wrong_stream(self):
        for route, lead in self.leads.items():
            info = self.fresh(route)
            media.fresh(route, lead, info)
            changes = dict(id='wrong', title='', channel_url='other', uploader='wrong',
                license=None, duration=0, webpage_url='other', format_id='399',
                acodec='aac', ext='webm', vcodec='av01', fps=24, width=1280,
                height=720, protocol='m3u8_native', filesize=None, has_drm=True,
                age_limit=18, is_live=True, requested_formats=[{}])
            if route == '115':
                changes['description'] = ''
            for key, value in changes.items():
                with self.subTest(route=route, key=key), self.assertRaises(media.Hold):
                    media.fresh(route, lead, dict(info, **{key:value}))
            for visibility in (None, 'private', 'unlisted', 'needs_auth', 'subscriber_only'):
                with self.assertRaisesRegex(media.Hold, 'not-public'):
                    media.fresh(route, lead, dict(info, availability=visibility))

    def test_single_silent_avc_probe_exact_bytes(self):
        for route, lead in self.leads.items():
            _, _, _, fps, size = media.ROUTES[route]
            stream = dict(codec_type='video',codec_name='h264',width=1920,height=1080,avg_frame_rate=f'{fps}/1')
            probe = dict(streams=[stream],format=dict(duration=str(lead['duration']-.2)))
            media.measured(route, lead, probe, size)
            with self.assertRaises(media.Hold):
                media.measured(route, lead, probe, size+1)
            for changes in (dict(codec_name='av1'), dict(width=1080), dict(avg_frame_rate='24/1')):
                with self.assertRaises(media.Hold):
                    media.measured(route, lead, dict(probe, streams=[dict(stream,**changes)]), size)
            for changed in (dict(probe, streams=[stream, dict(codec_type='audio')]),
                            dict(probe, format=dict(duration=12))):
                with self.assertRaises(media.Hold):
                    media.measured(route, lead, changed, size)

    def test_inventory_preserves_missing_partial_and_completed(self):
        with TemporaryDirectory(dir=D/'temp') as tmp:
            folder = Path(tmp)/'example'
            self.assertEqual(media.inventory(folder), 'absent')
            folder.mkdir()
            self.assertEqual(media.inventory(folder), 'empty')
            part = folder/'sample'
            part.write_bytes(b'test only')
            self.assertEqual(media.inventory(folder), 'partial')
            record = dict(id='example',name='sample',sha256=sha(part),publicUseConfirmed=False,license=media.CC)
            store(folder/'evidence.json', record)
            self.assertEqual(media.inventory(folder), 'recorded')
            for changes in ({'name':'../example2'}, {'sha256':'bad'}, {'publicUseConfirmed':True}):
                store(folder/'evidence.json', dict(record, **changes))
                self.assertEqual(media.inventory(folder), 'inspect-evidence')
            self.assertEqual(part.read_bytes(), b'test only')

    def test_no_automatic_backup_on_network_or_transfer_failure(self):
        key = 'a'*64
        start = dict(route='113',driver=key)
        result = dict(status='hold',phase='refresh',reason='no-matching-avc')
        self.assertTrue(media.alternate_allowed(key,start,result))
        self.assertFalse(media.alternate_allowed('b'*64,start,result))
        for changed in (dict(phase='transfer'),dict(status='acquired-only'),dict(reason='http-403'),
                        dict(reason='timeout'),dict(reason='inspection-required')):
            self.assertFalse(media.alternate_allowed(key,start,dict(result,**changed)))

    def test_safe_diagnostics_and_exclusive_record(self):
        self.assertEqual(media.reason(ValueError('HTTP Error 403: private material')), 'http-403')
        self.assertEqual(media.reason(ValueError('Requested format is not available')), 'format-unavailable')
        self.assertEqual(media.reason(ValueError('untrusted response')), 'inspection-required')
        self.assertEqual(media.reason(TimeoutError()), 'timeout')
        with TemporaryDirectory(dir=D/'temp') as tmp:
            start = Path(tmp)/'start.json'
            media.create(start, dict(route='113'))
            before = sha(start)
            with self.assertRaises(FileExistsError):
                media.create(start, dict(route='113-alt'))
            self.assertEqual(sha(start), before)


if __name__ == '__main__':
    unittest.main()
