# Photo checks (macOS)

Small Swift programs that use Apple Vision on your Mac. They only read files, and print one JSON line per result.

| Program | Finds | Input |
|---|---|---|
| `photo_quality.swift` | Overall look and face quality | A text file with one photo path per line |
| `foggy_faces.swift` | Faces lost in light | Same |
| `text_and_faces.swift` | Text, faces and labels, for screenshots and memes | Same |
| `video_quality.swift` | Looks at three moments in each video | One video path per line |
| `similar_photos.swift` | How alike neighbouring photos are | Groups of photos taken close together |

```bash
swiftc -O photo_quality.swift -o photo_quality
./photo_quality photos.txt > quality.jsonl
```

Read the top of each file before using it. [`rate.py`](../rate.py) runs `photo_quality` and `similar_photos` for you. The others aren't connected yet; the rules are in
[PHOTO-TOOL-SPEC.md](../PHOTO-TOOL-SPEC.md).
