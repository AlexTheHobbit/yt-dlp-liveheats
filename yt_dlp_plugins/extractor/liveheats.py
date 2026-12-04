"""yt-dlp extractor plugin for LiveHeats heat replays.

Handles any liveheats.com link that carries a ``heatId`` query parameter, e.g.
https://liveheats.com/events/466238/schedule?watch=replay&heatId=3360622&replayId=88973
"""
import json

from yt_dlp.extractor.common import InfoExtractor
from yt_dlp.utils import ExtractorError, int_or_none, parse_qs, traverse_obj

_HEAT_REPLAYS_QUERY = '''query getHeatReplays($heatId: ID!) {
  heat(id: $heatId) {
    id
    round
    position
    eventDivision {
      event { id name }
      division { name }
    }
    replays {
      id
      url
      stream { id name metadata { thumbnailUrl } }
    }
  }
}'''


class LiveHeatsIE(InfoExtractor):
    IE_NAME = 'liveheats'
    IE_DESC = 'LiveHeats heat replays'
    _VALID_URL = r'https?://(?:www\.)?liveheats\.com/[^?#]*\?(?:[^#]*&)?heatId=(?P<id>\d+)'
    _API_URL = 'https://liveheats.com/api/graphql'
    _TESTS = [{
        'url': 'https://liveheats.com/events/466238/schedule?watch=replay&heatId=3360622&replayId=88973',
        'info_dict': {
            'id': '3360622-88973',
            'ext': 'mp4',
            'title': 'Australian Junior Surfing Titles 2026 - U16 Men - Round 4 Heat 3',
            'series': 'Australian Junior Surfing Titles 2026',
            'timestamp': 1796356050,
            'duration': 1239,
        },
        'params': {'skip_download': 'm3u8'},
    }, {
        'url': 'https://www.liveheats.com/events/466238/results?heatId=3360622',
        'only_matching': True,
    }]

    def _real_extract(self, url):
        heat_id = self._match_id(url)
        replay_id = traverse_obj(parse_qs(url), ('replayId', -1))

        data = self._download_json(
            self._API_URL, heat_id, 'Downloading heat replays',
            query={
                'operationName': 'getHeatReplays',
                'query': _HEAT_REPLAYS_QUERY,
                'variables': json.dumps({'heatId': heat_id}),
            },
            headers={'Referer': 'https://liveheats.com/'})

        if traverse_obj(data, ('errors', ..., 'message', {str}, any)):
            raise ExtractorError(f'LiveHeats API error: {data["errors"][0]["message"]}', expected=True)
        heat = traverse_obj(data, ('data', 'heat', {dict}))
        if not heat:
            raise ExtractorError('Heat not found', expected=True)

        replays = [r for r in traverse_obj(heat, ('replays', ..., {dict})) if r.get('url')]
        if replay_id:
            # Fall back to every replay if the requested one is missing
            replays = [r for r in replays if str(r.get('id')) == replay_id] or replays
        if not replays:
            raise ExtractorError('This heat has no replay yet', expected=True)

        event = traverse_obj(heat, ('eventDivision', 'event', 'name', {str})) or 'LiveHeats'
        division = traverse_obj(heat, ('eventDivision', 'division', 'name', {str}))
        position = int_or_none(heat.get('position'))
        heat_label = ' '.join(filter(None, [
            heat.get('round'), f'Heat {position + 1}' if position is not None else None]))
        title = ' - '.join(filter(None, [event, division, heat_label]))

        entries = []
        for idx, replay in enumerate(replays, 1):
            video_id = f'{heat_id}-{replay.get("id")}'
            m3u8_url = replay['url']
            # Mux replay URLs clip a recorded stream with program_start_time/program_end_time
            qs = parse_qs(m3u8_url)
            start = int_or_none(traverse_obj(qs, ('program_start_time', -1)))
            end = int_or_none(traverse_obj(qs, ('program_end_time', -1)))
            entries.append({
                'id': video_id,
                'title': title if len(replays) == 1 else f'{title} (part {idx})',
                'formats': self._extract_m3u8_formats(m3u8_url, video_id, 'mp4', m3u8_id='hls'),
                'thumbnail': traverse_obj(replay, ('stream', 'metadata', 'thumbnailUrl', {str})),
                'series': event,
                'timestamp': start,
                'duration': end - start if start and end and end > start else None,
                'webpage_url': url,
            })

        if len(entries) == 1:
            return entries[0]
        return self.playlist_result(entries, heat_id, title)
