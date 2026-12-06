import streamlit as st

from pathlib import Path
from PIL import Image, ImageDraw

from media_utils import (
    get_media_type,
    get_total_label,
    get_creator_label,
    get_progress_label,
    format_progress
)

from storage import save_stories
from media_utils import MEDIA_TYPES

BASE_DIR = Path(__file__).resolve().parent


# Display saved cover or default placeholder
def show_cover(story, width="stretch"):

    cover = story.get("cover_image", "")

    if cover:

        cover_path = BASE_DIR / cover

        if cover_path.is_file():

            st.image(
                str(cover_path),
                width=width
            )

            return

    # Default cover for stories without images
    image = Image.new(
        "RGB",
        (400, 600),
        "#E5EBF0"
    )

    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle(
        (35, 35, 365, 565),
        radius=20,
        outline="#6E8CA0",
        width=3
    )

    draw.text(
        (200, 270),
        "STORYMAP",
        fill="#2D3A40",
        anchor="mm",
        font_size=30
    )

    draw.text(
        (200, 315),
        "No Cover",
        fill="#657580",
        anchor="mm",
        font_size=20
    )

    st.image(image, width=width)

# Select a story from the dashboard
def select_story(story_id):

    st.session_state.selected_story_id = story_id
# Story cover gallery
def show_story_gallery(stories):

    if not stories:

        st.info("Your story library is empty.")
        return

    for start in range(0, len(stories), 4):

        columns = st.columns(4)

        batch = stories[start:start + 4]

        for column, story in zip(columns, batch):

            with column:

                with st.container(border=False):

                    show_cover(story)

                    st.markdown(
                        "**" + story["title"] + "**"
                    )

                    st.caption(
                        story.get("author")
                        or "Unknown Creator"
                    )

                    st.caption(
                        get_media_type(story)
                        + " | "
                        + story.get("genre", "Other")
                    )
                    current = get_story_progress(story)

                    total = max(1, story["total_chapters"])

                    st.progress(current / total)

                    st.caption(get_story_status(story))

                    is_selected = (
                        st.session_state.get("selected_story_id")
                        == story["id"]
                    )

                    st.button(
                        "✓ Selected" if is_selected else "Select Story",
                        key=f"select_story_{story['id']}",
                        disabled=is_selected,
                        type="primary" if is_selected else "secondary",
                        width="stretch",
                        on_click=select_story,
                        args=(story["id"],)
                    )

# Main Dashboard
# Get saved reading or watching progress
def get_story_progress(story):

    total = max(
        1,
        int(story.get("total_chapters", 1))
    )

    current = int(
        story.get("current_progress", 0)
    )

    return max(0, min(current, total))


# Get reading or watching status
def get_story_status(story):

    current = get_story_progress(story)

    total = story["total_chapters"]

    if current == 0:

        return "Not Started"

    if current >= total:

        return "Completed"

    if get_media_type(story) in [
        "Book / Novel",
        "Manga / Webtoon"
    ]:

        return "Currently Reading"

    return "Currently Watching"


# Display story progress
def show_story_progress(stories):

    if not stories:

        st.info("No stories added yet.")
        return

    for story in stories:

        current = get_story_progress(story)

        total = max(
            1,
            story["total_chapters"]
        )

        progress = current / total

        with st.container(border=True):

            col1, col2 = st.columns([1, 5])

            with col1:

                show_cover(story, width=65)

            with col2:

                st.write(story["title"])

                st.progress(progress)

                if get_media_type(story) == "Movie":

                    st.caption(
                        f"{current}% / 100%"
                    )

                else:

                    st.caption(
                        f"{current} / {total} "
                        f"{get_progress_label(story)}s"
                    )

                st.caption(
                    get_story_status(story)
                )

def show_dashboard(stories, active_story):
    st.markdown("""
    <style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 1.5rem;
        padding-left: 2rem;
        padding-right: 2rem;
        max-width: 1600px;
    }

    h1 {
        font-size: 2.2rem !important;
    }

    h2 {
        font-size: 1.5rem !important;
    }

    h3 {
        font-size: 1.15rem !important;
    }

    [data-testid="stMetric"] {
        padding: 0px;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.7rem;
        color: #6E8CA0;
    }

    [data-testid="stImage"] img {
        border-radius: 8px;
    }

    [data-testid="stVerticalBlock"] {
        gap: 0.8rem;
    }

    .stButton > button {
        border-radius: 8px;
    }

    hr {
        margin: 0.8rem 0;
    }

    </style>
    """, unsafe_allow_html=True)


    st.title("Your Story Library")

    st.caption(
        "Every story has a world of its own."
    )

    # Summary metrics
    total_stories = len(stories)

    total_characters = sum(
        len(s.get("characters", []))
        for s in stories
    )

    total_relationships = sum(
        len(s.get("relationships", []))
        for s in stories
    )

    total_events = sum(
        len(s.get("events", []))
        for s in stories
    )

    metrics = [
        ("Stories", total_stories),
        ("Characters", total_characters),
        ("Relationships", total_relationships),
        ("Events", total_events)
    ]

    columns = st.columns(4)

    for column, (label, value) in zip(
        columns, metrics
    ):

        with column:

            with st.container(border=True):

                st.metric(label, value)

    st.divider()

    # Search and filter stories
    search_col, filter_col = st.columns([3, 1])

    with search_col:

        search = st.text_input(
            "Search Stories",
            placeholder="Search by title or creator..."
        )

    with filter_col:

        selected_media = st.selectbox(
            "Media Type",
            ["All Media"] + MEDIA_TYPES
        )

    filtered_stories = []

    for story in stories:

        search_match = (
            search.casefold()
            in story["title"].casefold()
            or search.casefold()
            in story.get("author", "").casefold()
        )

        media_match = (
            selected_media == "All Media"
            or get_media_type(story) == selected_media
        )

        if search_match and media_match:

            filtered_stories.append(story)

    # Separate unfinished and completed stories
    exploring_stories = [
        story for story in filtered_stories
        if get_story_status(story) != "Completed"
    ]

    completed_stories = [
        story for story in filtered_stories
        if get_story_status(story) == "Completed"
    ]

    left, right = st.columns([3, 1])

    # Main dashboard area
    with left:

        with st.container(border=True):

            st.subheader("Continue Exploring")

            if exploring_stories:

                show_story_gallery(exploring_stories)

            else:

                st.info("No stories to explore.")

        with st.container(border=True):

            st.subheader("Story Progress")

            show_story_progress(filtered_stories)

        with st.container(border=True):

            st.subheader("Your Collection")

            if not stories:

                st.info("No stories added yet.")

            else:

                media_counts = {}

                for story in stories:

                    media = get_media_type(story)

                    media_counts[media] = (
                        media_counts.get(media, 0) + 1
                    )

                for media, count in media_counts.items():

                    col1, col2 = st.columns([3, 1])

                    col1.write(media)
                    col2.write(count)
        with st.container(border=True):

            st.subheader("Completed Stories")

            if completed_stories:

                show_story_gallery(completed_stories)

            else:

                st.info("No completed stories yet.")

        with st.container(border=True):

            st.subheader("Recently Added")

            for story in reversed(stories[-3:]):

                col1, col2 = st.columns([1, 5])

                with col1:

                    show_cover(story, width=65)

                with col2:

                    st.markdown(
                        "**" + story["title"] + "**"
                    )

                    st.caption(
                        get_media_type(story)
                    )

                    st.write(
                        story.get("description", "")[:100]
                        or "No description available."
                    )

    # Right side panel
    with right:

        with st.container(border=True):

            st.subheader("Story Profile")

            if active_story is None:

                st.info("Select a story first.")

            else:

                show_cover(active_story)

                st.subheader(
                    active_story["title"]
                )

                st.caption(
                    get_media_type(active_story)
                    + " | "
                    + active_story.get("genre", "Other")
                )

                st.write(
                    get_creator_label(active_story)
                    + ": "
                    + (
                        active_story.get("author")
                        or "Unknown"
                    )
                )

                st.divider()

                st.metric(
                    get_total_label(active_story),
                    active_story["total_chapters"]
                )

                st.metric(
                    "Characters",
                    len(
                        active_story.get(
                            "characters", []
                        )
                    )
                )

                st.metric(
                    "Relationships",
                    len(
                        active_story.get(
                            "relationships", []
                        )
                    )
                )

                st.metric(
                    "Events",
                    len(
                        active_story.get(
                            "events", []
                        )
                    )
                )

                st.divider()

                st.subheader("Your Progress")

                current = get_story_progress(active_story)

                total = active_story["total_chapters"]

                st.progress(current / max(1, total))

                st.caption(get_story_status(active_story))

                new_progress = st.number_input(
                    "Current " + get_progress_label(active_story),
                    min_value=0,
                    max_value=total,
                    value=current,
                    key=f"progress_{active_story['id']}"
                )

                if st.button(
                    "Update Progress",
                    key=f"update_{active_story['id']}",
                    type="primary",
                    width="stretch"
                ):

                    active_story["current_progress"] = int(new_progress)

                    save_stories(stories)

                    st.rerun()


                st.divider()

                st.write(
                    active_story.get("description")
                    or "No description available."
                )

    st.caption(
        "StoryMap — Every story is connected."
    )
