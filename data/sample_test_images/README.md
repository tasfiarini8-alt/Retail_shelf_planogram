# Demo query images

These four images are held-out Coffee/Tea queries from the frozen local cell 39 test split. They are examples for the Streamlit uploader, not reference images. Keep this folder separate from `data/reference_coffee/`.

| File | Ground truth | Research-run prediction at threshold 44 | Score |
|---|---|---|---:|
| `known_coffee_correct_59.jpg` | Known Coffee | Known Coffee | 153 |
| `unknown_tea_correct_82.jpg` | Unknown Tea | Unknown Tea | 16 |
| `unknown_tea_false_positive_8.jpg` | Unknown Tea | Known Coffee | 77 |
| `known_coffee_false_negative_82.jpg` | Known Coffee | Unknown Tea | 15 |

The scores use the research evaluation's frozen reference set. The app has a separate reference gallery and starts at threshold 35, so app scores may differ. Sample images were copied without modification from the GroZi archive; see the project README for the dataset use note.
