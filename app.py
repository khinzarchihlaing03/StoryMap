import streamlit as st
from characters import show_characters
from relationships import show_relationships
from character_map import show_character_map
from timeline import show_timeline
from story_stats import show_statistics
from text_analyzer import show_text_analyzer
from image_utils import save_cover_image
from dashboard import show_dashboard

from media_utils import (
    MEDIA_TYPES,
    get_media_type,
    get_progress_label,
    get_total_label,
    get_creator_label,
    format_progress
)

from storage import (
    load_stories,
    save_stories,
    create_story,
    get_story,
    delete_story
)


# Page configuration
st.set_page_config(
    page_title="StoryMap",
    page_icon="📚",
    layout="wide"
)


# Load stories from JSON
stories = load_stories()


# Initialize session state
if "selected_story_id" not in st.session_state:
    st.session_state.selected_story_id = None

# Apply pending story selection before creating widgets
if "pending_story_id" in st.session_state:

    st.session_state.selected_story_id = (
        st.session_state.pop("pending_story_id")
    )

# Sidebar
with st.sidebar:

    st.title("📚 StoryMap")
    st.caption("Every story is connected.")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "My Stories",
            "Characters",
            "Relationships",
            "Character Map",
            "Story Timeline",
            "Text Analyzer",
            "Statistics"
        ]
    )

    st.divider()

   
    # Story selection
    if stories:

        story_ids = [
            story["id"] for story in stories
        ]

        story_titles = {
            story["id"]: story["title"]
            for story in stories
        }

        if st.session_state.selected_story_id not in story_ids:
            st.session_state.selected_story_id = story_ids[0]

        st.selectbox(
            "Active Story",
            options=story_ids,
            format_func=lambda sid: story_titles[sid],
            key="selected_story_id"
        )

    else:

        st.session_state.pending_story_id = None
        st.caption("No stories created yet.")

    st.divider()

    st.caption("StoryMap v1.0")
    st.caption("Open Source Software Project")


# Get currently selected story
active_story = get_story(
    stories,
    st.session_state.selected_story_id
)


# ==================================
# DASHBOARD
# ==================================


if page == "Dashboard":

    show_dashboard(stories, active_story)


# ==================================
# MY STORIES
# ==================================

elif page == "My Stories":

    st.title("📚 My Stories")
    st.caption("Manage your personal story collection.")

    # Create story form
    with st.expander("＋ Create a New Story", expanded=True):
        media_type = st.selectbox(
            "Media Type",
            MEDIA_TYPES,
            key="new_story_media_type"
        )

        media_preview = {
            "media_type": media_type
        }

        progress_label = get_progress_label(
            media_preview
        )

        with st.form("create_story_form", clear_on_submit=True):

            title = st.text_input("Story Title")

            col1, col2 = st.columns(2)

            with col1:
                author = st.text_input(get_creator_label(media_preview))

            with col2:
                genre = st.selectbox(
                    "Genre",
                    ["Fantasy","Romance","Mystery","Adventure","Science Fiction","Drama","Horror","Comedy","Other"]
                )

            
            if media_type == "Movie":

                chapters = 100

                st.info(
                    "Movie progress is tracked from 1% to 100%."
                )

            else:

                chapters = st.number_input(
                    get_total_label(media_preview),
                    min_value=1,
                    max_value=10000,
                    value=10
                )

            cover_file = st.file_uploader(
                "Story Cover Image",
                type=["png", "jpg", "jpeg"],
                key="create_cover"
            )

            description = st.text_area(
                "Story Description"
            )

            submitted = st.form_submit_button(
                "Create Story",
                use_container_width=True
            )

            if submitted:

                if not title.strip():

                    st.error("Please enter a story title.")

                else:

                    new_story = create_story(
                        title,
                        author,
                        genre,
                        description,
                        chapters,
                        media_type=media_type
                    )

                    new_story["cover_image"] = save_cover_image(cover_file)

                    stories.append(new_story)
                    save_stories(stories)

                    st.session_state.pending_story_id = (
                        new_story["id"]
                    )

                    st.rerun()

    st.divider()

    # Display story collection
    st.subheader("Your Story Collection")

    if not stories:

        st.info(
            "Your collection is empty. Create your first story!"
        )

    else:

        for story in stories:

            with st.container(border=True):

                if story.get("cover_image"):
                            st.image(
                                story["cover_image"],
                                width=140
                            )

                st.subheader("📖 " + story["title"])

                st.caption(
                    f'{story["genre"]} | '
                    f'{story["author"] or "Unknown Author"}'
                )

                st.write(
                    story["description"]
                    or "No description available."
                )

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Chapters",
                    story["total_chapters"]
                )

                col2.metric(
                    "Characters",
                    len(story["characters"])
                )

                col3.metric(
                    "Relationships",
                    len(story["relationships"])
                )

                # Edit story
                with st.expander("Edit Story"):

                    with st.form(f'edit_{story["id"]}'):

                        new_title = st.text_input(
                            "Title",
                            value=story["title"]
                        )

                        new_author = st.text_input(
                            get_creator_label(story),
                            value=story["author"]
                        )

                        new_genre = st.text_input(
                            "Genre",
                            value=story["genre"]
                        )

                        new_description = st.text_area(
                            "Description",
                            value=story["description"]
                        )
                        new_cover_file = st.file_uploader(
                            "Change Cover Image",
                            type=["png", "jpg", "jpeg"],
                            key=f"cover_{story['id']}"
                        )

                        remove_cover = st.checkbox(
                            "Remove Current Cover Image",
                            key=f"remove_cover_{story['id']}"
                        )

                        if get_media_type(story) == "Movie":

                            new_chapters = 100

                            st.info("Movie progress: 1% to 100%")

                        else:

                            new_chapters = st.number_input(
                                get_total_label(story),
                                min_value=1,
                                max_value=10000,
                                value=story["total_chapters"]
                            )

                        updated = st.form_submit_button(
                            "Save Changes"
                        )

                        if updated:

                            if not new_title.strip():

                                st.error("Title cannot be empty.")

                            else:

                                story["title"] = new_title.strip()
                                story["author"] = new_author.strip()
                                story["genre"] = new_genre
                                story["description"] = new_description
                                story["total_chapters"] = new_chapters

                                if remove_cover:
                                    story["cover_image"] = ""

                                elif new_cover_file is not None:
                                    story["cover_image"] = save_cover_image(
                                        new_cover_file
                                    )

                                save_stories(stories)
                                st.rerun()

                # Delete story
                with st.expander("Delete Story"):

                    st.warning(
                        "This will permanently delete this story "
                        "and all its related data."
                    )

                    confirmed = st.checkbox(
                        "I understand",
                        key=f'confirm_{story["id"]}'
                    )

                    if st.button(
                        "Delete",
                        key=f'delete_{story["id"]}',
                        disabled=not confirmed
                    ):

                        updated_stories = delete_story(
                            stories,
                            story["id"]
                        )

                        save_stories(updated_stories)

                        if (
                            st.session_state.selected_story_id
                            == story["id"]
                        ):
                            st.session_state.pending_story_id = None

                        st.rerun()
# CHARACTERS

elif page == "Characters":
    show_characters(stories, active_story)

# RELATIONSHIPS

elif page == "Relationships":
    show_relationships(stories, active_story)

# CHARACTER MAP
elif page == "Character Map":
    show_character_map(active_story)

# STORY TIMELINE
elif page == "Story Timeline":
    show_timeline(stories, active_story)

# STATISTICS
elif page == "Statistics":
    show_statistics(active_story)

# TEXT ANALYZER
elif page == "Text Analyzer":
    show_text_analyzer(stories, active_story)

# ==================================
# OTHER PAGES
# ==================================

else:

    st.title(page)

    if active_story is None:

        st.warning(
            "Please create a story in My Stories first."
        )

    else:

        st.caption(
            "Active Story: " + active_story["title"]
        )

        st.info("This feature is under development.")
