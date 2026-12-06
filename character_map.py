import streamlit as st
import streamlit.components.v1 as components
import networkx as nx
from pyvis.network import Network
from html import escape
from image_utils import get_image_data_uri
from media_utils import get_saved_progress

from media_utils import (
    get_media_type,
    get_progress_label,
    format_progress
)


# Relationship colors
relationship_colors = {
    "Friend": "#22C55E",
    "Family": "#EC4899",
    "Colleague": "#64748B",
    "Enemy": "#EF4444",
    "Rival": "#F97316",
    "Romance": "#E11D48",
    "Mentor": "#3B82F6",
    "Ally": "#14B8A6",
    "Unknown": "#9CA3AF"
}


def show_character_map(story):

    st.title("Character Map")

    if story is None:
        st.warning("Please create a story first.")
        return

    progress_label = get_progress_label(story)

    st.caption("Active Story: " + story["title"])

    st.caption("Media Type: " + get_media_type(story))

    characters = story["characters"]
    relationships = story["relationships"]

    if not characters:
        st.warning("Please add characters first.")
        return

    # Spoiler-free settings
    spoiler_free = st.checkbox(
        "Enable Spoiler-free Mode",
        value=True
    )

    if spoiler_free:

       current_chapter = st.number_input(
            f"Current {progress_label}",
            min_value=0,
            max_value=story["total_chapters"],
            value=get_saved_progress(story),
            key=f"map_{story['id']}_{get_saved_progress(story)}"
        )

    else:
        current_chapter = story["total_chapters"]

    # Filter characters by chapter
    visible_characters = []

    for character in characters:

        if character["first_chapter"] <= current_chapter:
            visible_characters.append(character)

    visible_ids = []

    for character in visible_characters:
        visible_ids.append(character["id"])

    # Filter relationships
    visible_relationships = []

    for relationship in relationships:

        if (
            relationship["chapter"] <= current_chapter
            and relationship["source"] in visible_ids
            and relationship["target"] in visible_ids
        ):
            visible_relationships.append(relationship)

    # Keep the latest relationship between each pair
    latest_relationships = {}

    for relationship in visible_relationships:

        pair = tuple(sorted([
            relationship["source"],
            relationship["target"]
        ]))

        if pair not in latest_relationships:

            latest_relationships[pair] = relationship

        elif (
            relationship["chapter"]
            >= latest_relationships[pair]["chapter"]
        ):

            latest_relationships[pair] = relationship

    # Create NetworkX graph
    graph = nx.Graph()

    for character in visible_characters:

        graph.add_node(
            character["id"],
            label=character["name"],
            color=character["color"],
            title=escape(character["name"])
        )

    for relationship in latest_relationships.values():

        graph.add_edge(
            relationship["source"],
            relationship["target"],
            label=relationship["type"],
            color=relationship_colors.get(
                relationship["type"],
                "#9CA3AF"
            ),
            title=(
                escape(relationship["type"])
                + " | Chapter "
                + str(relationship["chapter"])
            )
        )

    # Display statistics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Visible Characters",
        graph.number_of_nodes()
    )

    col2.metric(
        "Visible Connections",
        graph.number_of_edges()
    )

    col3.metric(
        "Current Progress",
    format_progress(story, current_chapter)
    )

    st.divider()

    if graph.number_of_nodes() == 0:
        st.info("No characters revealed in this chapter.")
        return

    # Create interactive graph with PyVis
    network = Network(
        height="550px",
        width="100%",
        bgcolor="#FFFFFF",
        font_color="#2D3A40",
        directed=False,
        cdn_resources="in_line"
    )

    # Find characters using their IDs
    character_lookup = {
        character["id"]: character
        for character in story["characters"]
    }

    # Add character nodes
    for node_id, data in graph.nodes(data=True):

        character = character_lookup.get(
            node_id, {}
        )

        image_uri = get_image_data_uri(
            character.get("image", "")
        )

        # Character with photo
        if image_uri:

            network.add_node(
                node_id,
                label=data["label"],
                title=data["title"],
                shape="circularImage",
                image=image_uri,
                color={
                    "border": data["color"],
                    "background": "#FFFFFF"
                },
                size=32,
                borderWidth=3,
                font={
                    "size": 14,
                    "color": "#2D3A40",
                    "face": "Arial",
                    "background": "#FFFFFF",
                    "vadjust": 5
                }
            )

        # Character without photo
        else:

            network.add_node(
                node_id,
                label=data["label"],
                title=data["title"],
                shape="circle",
                color=data["color"],
                borderWidth=2,
                font={
                    "size": 16,
                    "color": "#2D3A40",
                    "face": "Arial"
                }
            )


    for source, target, data in graph.edges(data=True):
        network.add_edge(
            source,
            target,
            label=data["label"],
            color=data["color"],
            title=data["title"],
            width=1.8,
            font={
                "size": 12,
                "align": "middle",
                "background": "#FFFFFF"
            },
            smooth=False
        )

    network.set_options("""
    {
        "physics": {
            "enabled": true,
            "barnesHut": {
                "gravitationalConstant": -5000,
                "centralGravity": 0.1,
                "springLength": 200,
                "springConstant": 0.04,
                "damping": 0.3,
                "avoidOverlap": 1
            }
        }
    }
    """)

    # Display graph in Streamlit
    graph_html = network.generate_html()

    components.html(
        graph_html,
        height=570,
        scrolling=False
    )

    st.caption(
        "Drag characters to move them. "
        "Scroll to zoom in or out."
    )

    # Display relationship legend
    st.subheader("Relationship Types")

    legend_columns = st.columns(3)

    for index, (name, color) in enumerate(
        relationship_colors.items()
    ):

        with legend_columns[index % 3]:

            st.markdown(
                f"<span style='color:{color};"
                f"font-size:20px;'>●</span> {name}",
                unsafe_allow_html=True
            )

    st.divider()

    # Character information
    st.subheader("Character Information")

    character_names = {}

    for character in visible_characters:

        character_names[character["id"]] = character["name"]

    selected_id = st.selectbox(
        "Select a Character",
        list(character_names.keys()),
        format_func=lambda cid: character_names[cid]
    )

    for character in visible_characters:

        if character["id"] == selected_id:

            st.write("**Name:**", character["name"])

            st.write(
                "**First Appearance:**",
                "Chapter " + str(character["first_chapter"])
            )

            st.write(
                "**Connections:**",
                graph.degree(selected_id)
            )

            if not spoiler_free:

                st.write("**Role:**", character["role"])

                st.write(
                    "**Personality:**",
                    character["personality"]
                )

                st.write(
                    "**Description:**",
                    character["description"]
                )
