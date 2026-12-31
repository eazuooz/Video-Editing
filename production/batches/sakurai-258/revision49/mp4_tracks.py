"""Ensure that the English MP4 text track remains optional."""
def optional_subtitles(file):
    # FFmpeg enables the first mov_text track even when disposition is unset.
    # This video already has Korean burn-ins. Leave the English track opt-in.
    import av
    with av.open(str(file)) as media:
        [english] = media.streams.subtitles
        assert english.metadata['language'] == 'eng' and english.index == 2
        track_id = english.id
    with file.open('r+b') as video:
        def boxes(start, stop, kind):
            while start < stop:
                video.seek(start)
                size = int.from_bytes(video.read(4), 'big')
                assert size >= 8 and start + size <= stop
                if video.read(4) == kind:
                    yield start + 8, start + size
                start += size
        [(begin, end)] = boxes(0, file.stat().st_size, b'moov')
        for a,b in boxes(begin, end, b'trak'):
            [(head, _)] = boxes(a, b, b'tkhd')
            video.seek(head)
            version, flags = video.read(1), video.read(3)
            video.seek(head + (12 if version == b'\0' else 20))
            if int.from_bytes(video.read(4), 'big') == track_id:
                video.seek(head+3)
                video.write(bytes([flags[-1] & 0xfe]))
                return
    raise ValueError(f'English track missing from {file}')
