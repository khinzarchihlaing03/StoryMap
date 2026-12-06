import streamlit as st

from storage import (
    create_character,
    delete_character,
    save_stories
)

from media_utils import (
    get_media_type,
    get_progress_label,
    format_progress
)

from image_utils import (
    prepare_image,
    save_character_image,
    get_image_path,
    delete_character_image
)


ROLES = [
    "Protagonist",
    "Antagonist",
    "Supporting",
    "Mentor",
    "Side Character",
    "Other"
]


# Display a character image or a color placeholder
def show_character_photo(character):

    image_path = get_image_path(
        character.get("image", "")
    )

    if image_path:

        st.image(
            str(image_path),
            width=140
        )

    else:

        st.markdown(
            f"""
            <div style="
                width:120px;
                height:120px;
                border-radius:50%;
                background:{character['color']};
                display:flex;
                align-items:center;
                justify-content:center;
                color:white;
                font-size:42px;
                font-weight:bold;
            ">
                {character['name'][0].upper()
                if character['name'][0].isalnum()
                else '?'}
            </div>
            """,
            unsafe_allow_html=True
        )


# Image upload and preview
def image_uploader(label, key):

    uploaded_file = st.file_uploader(
        label,
        type=["jpg", "jpeg", "png"],
        key=key
    )

    valid = True

    if uploaded_file is not None:

        try:

            preview = prepare_image(uploaded_file)

            st.image(
                preview,
                caption="Photo Preview",
                width=160
            )

        except Exception as error:

            st.error(
                "Invalid image: " + str(error)
            )

            valid = False

    return uploaded_file, valid


# Main characters page
def show_characters(stories, story):

    st.title("Characters")

    if story is None:

        st.warning("Please create a story first.")
        return

    st.caption(
        "Active Story: " + story["title"]
    )

    st.caption(
        "Media Type: " + get_media_type(story)
    )

    progress_label = get_progress_label(story)

    story_id = story["id"]

    add_version_key = f"add_version_{story_id}"

    if add_version_key not in st.session_state:
        st.session_state[add_version_key] = 0

    add_version = st.session_state[add_version_key]

    # ADD CHARACTER
    with st.expander(
        "Add New Character",
        expanded=True
    ):

        uploaded_file, valid_image = image_uploader(
            "Character Photo (Optional)",
            key=f"add_photo_{story_id}_{add_version}"
        )

        with st.form(
            f"add_character_{story_id}",
            clear_on_submit=True
        ):

            col1, col2 = st.columns(2)

            with col1:

                name = st.text_input(
                    "Character Name"
                )

                role = st.selectbox(
                    "Role",
                    ROLES
                )

            with col2:

                first_chapter = st.number_input(
                    f"First Appearance ({progress_label})",
                    min_value=1,
                    max_value=story["total_chapters"],
                    value=1
                )

                color = st.color_picker(
                    "Character Color",
                    "#6E8CA0"
                )

            personality = st.text_input(
                "Personality"
            )

            description = st.text_area(
                "Description"
            )

            submitted = st.form_submit_button(
                "Add Character",
                type="primary"
            )

            if submitted:

                if not name.strip():

                    st.error(
                        "Character name is required."
                    )

                elif any(
                    character["name"].casefold()
                    == name.strip().casefold()
                    for character in story["characters"]
                ):

                    st.error(
                        "This character already exists."
                    )

                elif not valid_image:

                    st.error(
                        "Please select a valid image."
                    )

                else:

                    image_filename = ""

                    try:

                        if uploaded_file is not None:

                            image_filename = (
                                save_character_image(
                                    uploaded_file
                                )
                            )

                        new_character = create_character(
                            name.strip(),
                            role,
                            description,
                            int(first_chapter),
                            personality,
                            color,
                            image=image_filename
                        )

                        story["characters"].append(
                            new_character
                        )

                        save_stories(stories)

                    except Exception as error:

                        st.error(str(error))

                    else:

                        st.session_state[
                            add_version_key
                        ] += 1

                        st.rerun()

    st.divider()

    # CHARACTER COLLECTION
    st.subheader("Character Collection")

    if not story["characters"]:

        st.info("No characters added yet.")
        return

    st.caption(
        f"{len(story['characters'])} characters"
    )

    # SEARCH AND FILTER
    col1, col2 = st.columns(2)

    with col1:

        search = st.text_input(
            "Search Characters",
            placeholder="Enter character name..."
        )

    with col2:

        selected_role = st.selectbox(
            "Filter by Role",
            ["All Roles"] + ROLES
        )

    visible_characters = []

    for character in story["characters"]:

        name_match = (
            search.casefold()
            in character["name"].casefold()
        )

        role_match = (
            selected_role == "All Roles"
            or character["role"] == selected_role
        )

        if name_match and role_match:
            visible_characters.append(character)

    if not visible_characters:

        st.info("No matching characters.")
        return

    # CHARACTER CARDS
    for character in visible_characters:

        character_id = character["id"]

        with st.container(border=True):

            photo_col, info_col = st.columns(
                [1, 3]
            )

            with photo_col:

                show_character_photo(character)

            with info_col:

                st.subheader(character["name"])

                st.caption(character["role"])

                st.write(
                    "First Appearance: "
                    + format_progress(
                        story,
                        character["first_chapter"]
                    )
                )

                st.write(
                    "Personality: "
                    + (
                        character.get("personality")
                        or "Not specified"
                    )
                )

                st.write(
                    character.get("description")
                    or "No description."
                )

            # EDIT CHARACTER
            with st.expander("Edit Character"):

                edit_version_key = (
                    f"edit_version_{character_id}"
                )

                if edit_version_key not in st.session_state:
                    st.session_state[edit_version_key] = 0

                edit_version = st.session_state[
                    edit_version_key
                ]

                new_photo, valid_photo = image_uploader(
                    "Replace Character Photo",
                    key=(
                        f"edit_photo_{character_id}"
                        f"_{edit_version}"
                    )
                )

                with st.form(
                    f"edit_form_{character_id}"
                ):

                    edit_name = st.text_input(
                        "Character Name",
                        value=character["name"]
                    )

                    current_role = character["role"]

                    role_index = (
                        ROLES.index(current_role)
                        if current_role in ROLES
                        else 0
                    )

                    edit_role = st.selectbox(
                        "Role",
                        ROLES,
                        index=role_index
                    )

                    edit_chapter = st.number_input(
                        f"First Appearance ({progress_label})",
                        min_value=1,
                        max_value=story["total_chapters"],
                        value=min(
                            character["first_chapter"],
                            story["total_chapters"]
                        )
                    )

                    edit_personality = st.text_input(
                        "Personality",
                        value=character.get(
                            "personality", ""
                        )
                    )

                    edit_description = st.text_area(
                        "Description",
                        value=character.get(
                            "description", ""
                        )
                    )

                    edit_color = st.color_picker(
                        "Character Color",
                        character["color"]
                    )

                    remove_photo = st.checkbox(
                        "Remove Current Photo"
                    )

                    save_edit = st.form_submit_button(
                        "Save Changes",
                        type="primary"
                    )

                    if save_edit:

                        duplicate = any(
                            other["id"] != character_id
                            and other["name"].casefold()
                            == edit_name.strip().casefold()
                            for other in story["characters"]
                        )

                        invalid_chapter = any(
                            character_id in [
                                rel["source"],
                                rel["target"]
                            ]
                            and rel["chapter"] < edit_chapter
                            for rel in story["relationships"]
                        )

                        if not edit_name.strip():

                            st.error("Name is required.")

                        elif duplicate:

                            st.error(
                                "This name already exists."
                            )

                        elif invalid_chapter:

                            st.error(
                                "First appearance cannot be "
                                "later than an existing "
                                "relationship."
                            )

                        elif not valid_photo:

                            st.error(
                                "Please select a valid image."
                            )

                        elif remove_photo and new_photo:

                            st.error(
                                "Choose either replace "
                                "or remove the photo."
                            )

                        else:

                            old_image = character.get(
                                "image", ""
                            )

                            image_filename = old_image

                            try:

                                if new_photo is not None:

                                    image_filename = (
                                        save_character_image(
                                            new_photo
                                        )
                                    )

                                elif remove_photo:

                                    image_filename = ""

                                character.update({
                                    "name": edit_name.strip(),
                                    "role": edit_role,
                                    "first_chapter": int(
                                        edit_chapter
                                    ),
                                    "personality": edit_personality,
                                    "description": edit_description,
                                    "color": edit_color,
                                    "image": image_filename
                                })

                                save_stories(stories)

                                if old_image != image_filename:

                                    delete_character_image(
                                        old_image
                                    )

                            except Exception as error:

                                st.error(str(error))

                            else:

                                st.session_state[
                                    edit_version_key
                                ] += 1

                                st.rerun()

            # DELETE CHARACTER
            with st.expander("Delete Character"):

                st.warning(
                    "Deleting this character will also "
                    "remove its relationships."
                )

                confirm_delete = st.checkbox(
                    "Confirm deletion",
                    key=f"confirm_{character_id}"
                )

                if st.button(
                    "Delete Character",
                    key=f"delete_{character_id}",
                    disabled=not confirm_delete
                ):

                    old_image = character.get(
                        "image", ""
                    )

                    delete_character(
                        story,
                        character_id
                    )

                    save_stories(stories)

                    delete_character_image(
                        old_image
                    )

                    st.rerun()
