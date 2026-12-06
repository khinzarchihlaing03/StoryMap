# 📚 StoryMap
## Live Demo

- [Project Website](https://khinzarchihlaing03.github.io/StoryMap/)
- [Launch StoryMap](https://storymap-iknd.onrender.com/)

### Every story is connected.

StoryMap is an open-source story management and character relationship visualization application built with Python and Streamlit.

It helps users organize stories, understand character relationships, track important events, and manage their reading or watching progress without unwanted spoilers.

StoryMap supports books, novels, manga, webtoons, dramas, TV series, anime, and movies.

## 1. Motivation

I enjoy reading novels and watching dramas and movies. However, when a story has many characters and complicated relationships, it can be difficult to remember everyone and understand how they are connected.

I wanted to create a tool that helps users organize characters, relationships, and important events in one place.

I also wanted to include a spoiler-free feature so that users can explore character relationships based on their current reading or watching progress.

## 2. Main Features

### Library Dashboard

- View stories with book covers and movie posters.
- Search stories by title or creator.
- Filter stories by media type.
- Select an active story directly from the dashboard.
- View story, character, relationship, and event statistics.
- Track reading and watching progress.
- Organize unfinished and completed stories.

### Story Management

- Create, edit, and delete stories.
- Upload, replace, and remove story cover images.
- Manage titles, creators, genres, and descriptions.
- Support different media types.

Supported media types:

- Book / Novel
- Manga / Webtoon
- Drama
- TV Series
- Anime
- Movie

Reading and watching progress is represented by chapters, episodes, or percentages depending on the media type.

### Character Management

- Add, edit, and delete characters.
- Upload character photos.
- Set character roles, personalities, and descriptions.
- Record first appearances.
- Customize character colors.
- Search and filter characters.

### Relationship Management

- Create and delete character relationships.
- Record when a relationship is revealed.
- Add descriptions to relationships.
- Track relationship changes throughout a story.
- Prevent duplicate and invalid relationships.

Supported relationship types include:

Friend, Family, Colleague, Enemy, Rival, Romance, Mentor, Ally, and Unknown.

### Interactive Character Map

- Visualize characters as nodes.
- Visualize relationships as connections.
- Display character photos inside circular nodes.
- Use different colors for relationship types.
- Drag and zoom the interactive network.
- Display the latest relationship between two characters.
- Explore character information.

### Spoiler-free Mode

Users can choose their current reading or watching progress.

The character map displays only characters and relationships revealed at or before the selected point.

Saved dashboard progress is also used as the initial progress value in the character map, timeline, and statistics pages.

### Story Timeline

- Record important story events.
- Automatically include character introductions.
- Automatically include relationship events.
- Organize events in chronological order.
- Filter events based on story progress.

### Text Analyzer

- Analyze user-provided story text.
- Detect known character names.
- Count character mentions.
- Identify characters appearing together in sentences.
- Suggest possible character connections.

The text analyzer uses regular expressions and character co-occurrence analysis. It does not use an external AI API.

### Story Statistics

- Display character connection counts.
- Calculate network density.
- Analyze character centrality.
- Display relationship distributions.
- Visualize results using interactive charts.
- Export statistical data as CSV files.

### Local Data Storage

- Save story information using JSON.
- Store uploaded images locally.
- Preserve stories and progress after restarting the application.
- Run without an external database.

## 3. Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### My Stories

![My Stories](screenshots/my_stories.png)

### Character Management

![Characters](screenshots/characters.png)

### Relationship Management

![Relationships](screenshots/relationships.png)

### Interactive Character Map

![Character Map](screenshots/character_map.png)

### Spoiler-free Mode

![Spoiler-free Mode](screenshots/spoiler_free.png)

### Story Timeline

![Story Timeline](screenshots/timeline.png)

### Statistics

![Statistics](screenshots/statistics.png)

### Text Analyzer

![Text Analyzer](screenshots/text_analyzer.png)

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application and user interface |
| NetworkX | Graph creation and network analysis |
| PyVis | Interactive character network visualization |
| Pandas | Data processing and CSV export |
| Plotly | Interactive statistical charts |
| Pillow | Image processing and resizing |
| JSON | Local data storage |
| HTML and CSS | User interface styling |
| Regular Expressions | Character name detection |

## 5. Installation

The application was developed using Python 3.13.7 on macOS.

### Online Version

StoryMap is deployed on Render and can be accessed
directly through a web browser without installation.

[Launch StoryMap](https://storymap-iknd.onrender.com)

### Local Installation

Requirements: Python 3.13, pip, and Git.

Clone the repository:

```bash
git clone https://github.com/khinzarchihlaing03/StoryMap.git
cd StoryMap
```

Create and activate a virtual environment (macOS/Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and run the application:

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## 6. How to Use

1. Open the application.
2. Go to My Stories.
3. Select a media type.
4. Create a new story and optionally upload a cover image.
5. Select the story as the active story.
6. Add characters and character photos.
7. Create relationships between characters.
8. Open the Character Map to explore connections.
9. Add important events to the Story Timeline.
10. Use the Text Analyzer and Statistics pages.
11. Update reading or watching progress from the dashboard.

## 7. Project Structure

```text
StoryMap/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── character_images/
│   ├── story_covers/
│   └── stories.json
├── demo_data/
│   ├── character_images/
│   ├── story_covers/
│   └── stories.json
├── docs/
│   ├── index.html
│   └── images/
│       ├── dashboard.png
│       ├── character_map.png
│       └── statistics.png
├── screenshots/
├── app.py
├── dashboard.py
├── storage.py
├── characters.py
├── relationships.py
├── character_map.py
├── timeline.py
├── story_stats.py
├── text_analyzer.py
├── media_utils.py
├── image_utils.py
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

Local data and uploaded image folders are excluded from version control for privacy.

The application creates the required data files and folders when needed.

## 8. File Descriptions

| File | Description |
|---|---|
| app.py | Main application, navigation, and story management |
| dashboard.py | Library dashboard and progress tracking |
| storage.py | JSON data loading and saving |
| characters.py | Character management |
| relationships.py | Relationship management and validation |
| character_map.py | Interactive character network |
| timeline.py | Story event organization |
| story_stats.py | Graph analysis and statistical visualization |
| text_analyzer.py | Character detection and co-occurrence analysis |
| media_utils.py | Media types and progress labels |
| image_utils.py | Character photos and story cover processing |
| config.toml | Streamlit theme configuration |
| requirements.txt | Required Python packages |

## 9. Implementation

### Character Network

Characters are represented as graph nodes, and relationships are represented as edges.

NetworkX is used to construct and analyze the graph. PyVis is used to display the interactive network in the browser.

### Spoiler-free Filtering

Each character has a first appearance value.

Each relationship and story event has a reveal value.

The application compares these values with the selected progress to determine which information should be displayed.

When a relationship changes, the character map displays the latest relationship revealed at the selected point.

### Reading and Watching Progress

The application uses a shared progress value for different media types.

- Books and novels use chapters.
- Dramas, TV series, and anime use episodes.
- Movies use percentages from 0 to 100.

The saved progress is stored in the local JSON file.

### Text Analysis

The text analyzer uses Python regular expressions to identify known character names.

Character co-occurrence is calculated by finding character names that appear together in sentences.

These connections are suggestions and do not automatically determine the actual relationship type.

### Image Processing

Pillow is used to resize uploaded images and prepare character photos and story covers.

Character photos are displayed in the network using image data encoding.

## 10. Software Testing

The application was manually tested during development.

| Test | Result |
|---|---|
| Story creation and management | Pass |
| Character management | Pass |
| Relationship management | Pass |
| Interactive character map | Pass |
| Story timeline | Pass |
| Text analyzer | Pass |
| Story statistics | Pass |
| Progress synchronization | Pass |
| Multimedia support | Pass |
| Local data persistence | Pass |

The application was tested using sample novel, drama, and movie data.

## 11. Limitations

- Character and relationship information must initially be entered by the user.
- Text analysis detects registered character names rather than understanding the complete meaning of a story.
- Suggested connections may not represent actual relationships.
- The application does not directly analyze video or audio files.
- Story data is stored locally rather than in a cloud database.
- The accuracy of spoiler-free filtering depends on the reveal information entered by the user.

## 12. Future Improvements

Possible future improvements include:

- Automatic character extraction.
- Support for character aliases.
- More advanced natural language processing.
- Story data import and export.
- Cloud data synchronization.
- Multiple user accounts.
- Improved mobile interface.
- Additional dashboard customization.

## 13. Open-source Libraries and Credits

StoryMap uses the following open-source libraries.

| Library | License | Official Repository |
|---|---|---|
| Streamlit | Apache 2.0 | [GitHub](https://github.com/streamlit/streamlit) |
| NetworkX | BSD 3-Clause | [GitHub](https://github.com/networkx/networkx) |
| PyVis | BSD 3-Clause | [GitHub](https://github.com/WestHealth/pyvis) |
| Pandas | BSD 3-Clause | [GitHub](https://github.com/pandas-dev/pandas) |
| Plotly | MIT | [GitHub](https://github.com/plotly/plotly.py) |
| Pillow | HPND | [GitHub](https://github.com/python-pillow/Pillow) |

The original developers and contributors retain their respective copyrights.

Each third-party library is distributed under its own license.

## 14. References

The following documentation and examples were used as technical references during development.

### Streamlit

- [Official Documentation](https://docs.streamlit.io/)
- [Forms](https://docs.streamlit.io/develop/concepts/architecture/forms)
- [Session State](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state)

### NetworkX

- [NetworkX Tutorial](https://networkx.org/documentation/stable/tutorial.html)
- [Centrality Algorithms](https://networkx.org/documentation/stable/reference/algorithms/centrality.html)

### PyVis and vis-network

- [PyVis Documentation](https://pyvis.readthedocs.io/en/latest/documentation.html)
- [vis-network Node Configuration](https://visjs.github.io/vis-network/docs/network/nodes.html)

### Pandas

- [Official Documentation](https://pandas.pydata.org/docs/)

### Plotly

- [Official Documentation](https://plotly.com/python/)

### Pillow

- [Official Documentation](https://pillow.readthedocs.io/en/stable/)


## 15. Code Attribution

This project was developed as an open-source software term project.

Official documentation and examples were used to understand library APIs and implementation methods.

In particular, Streamlit form examples were adapted for story, character, and relationship management.

NetworkX and PyVis documentation provided references for graph construction, character nodes, relationship edges, and interactive visualization.

The external libraries and technical references are acknowledged in this README.

## 16. Image Credits

Story covers and character photos can be uploaded by users.

Uploaded images remain in local storage and are not included in the public source code repository.

Users should only upload and distribute images for which they have appropriate permission.

The fictional story covers and character portraits
used in the demonstration screenshots were generated
using OpenAI's image generation tool specifically
for the StoryMap project.

## 17. License

This project is released under the MIT License.

See the [LICENSE](LICENSE) file for more information.

Third-party libraries remain subject to their
respective licenses.

## 18. Author

**Nan Khin Zar Chi Hlaing**

Student ID: 24102616

Seoul National University of Science and Technology

Open Source Software Term Project

2026

---

StoryMap — Every story is connected.
