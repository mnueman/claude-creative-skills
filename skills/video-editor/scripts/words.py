# words.py IN OUT.json [LANG]
import json, sys
from faster_whisper import WhisperModel
m = WhisperModel('small', compute_type='int8')   # 'large-v3' on a graphics card
segs, _ = m.transcribe(sys.argv[1], language=sys.argv[3] if len(sys.argv) > 3 else None, word_timestamps=True, vad_filter=True)
json.dump([dict(w=w.word.strip(), s=round(w.start, 2), e=round(w.end, 2)) for s in segs for w in s.words], open(sys.argv[2], 'w'), ensure_ascii=False)
