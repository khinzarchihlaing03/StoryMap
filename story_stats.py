import streamlit as st
import networkx as nx
import pandas as pd
import plotly.express as px
from media_utils import get_saved_progress

from media_utils import (
    get_media_type,
    get_progress_label,
    format_progress
)

def show_statistics(story):

    st.title("Story Statistics")

    if story is None:
        st.warning("Please create a story first.")
        return

    
    progress_label = get_progress_label(story)

    st.caption("Active Story: " + story["title"])

    st.caption("Media Type: " + get_media_type(story))

    current_chapter = st.number_input(
        f"Analyze Up To {progress_label}",
        min_value=0,
        max_value=story["total_chapters"],
        value=get_saved_progress(story),
        key=f"stats_{story['id']}_{get_saved_progress(story)}"
    )
    # Create graph
    graph = nx.Graph()

    character_names = {}

    # Add visible characters
    for character in story["characters"]:

        if character["first_chapter"] <= current_chapter:

            cid = character["id"]

            character_names[cid] = character["name"]

            graph.add_node(cid)

    # Find latest visible relationships
    latest_relationships = {}

    for relationship in story["relationships"]:

        source = relationship["source"]
        target = relationship["target"]

        if (
            relationship["chapter"] <= current_chapter
            and source in graph
            and target in graph
        ):

            pair = tuple(sorted([source, target]))

            if pair not in latest_relationships:

                latest_relationships[pair] = relationship

            elif (
                relationship["chapter"]
                >= latest_relationships[pair]["chapter"]
            ):

                latest_relationships[pair] = relationship

    # Add relationship edges
    for relationship in latest_relationships.values():

        graph.add_edge(
            relationship["source"],
            relationship["target"],
            type=relationship["type"]
        )

    if graph.number_of_nodes() == 0:
        st.info("No characters available for analysis.")
        return

    # Basic statistics
    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Characters",
        graph.number_of_nodes()
    )

    col2.metric(
        "Connections",
        graph.number_of_edges()
    )

    col3.metric(
        "Network Density",
        f"{nx.density(graph) * 100:.1f}%"
    )

    st.divider()

    # Graph centrality calculations
    if graph.number_of_nodes() > 1:
        degree_scores = nx.degree_centrality(graph)
    else:
        degree_scores = {
            node: 0.0 for node in graph.nodes()
        }

    bridge_scores = nx.betweenness_centrality(graph)

    # Create character statistics table
    results = []

    for cid in graph.nodes():

        results.append({
            "Character": character_names[cid],
            "Connections": graph.degree(cid),
            "Degree Centrality": round(
                degree_scores[cid], 3
            ),
            "Betweenness Centrality": round(
                bridge_scores[cid], 3
            )
        })

    df = pd.DataFrame(results)

    df = df.sort_values(
        by="Connections",
        ascending=False
    )

    # Connection chart
    st.subheader("Character Connections")

    fig = px.bar(
        df,
        x="Connections",
        y="Character",
        orientation="h",
        color="Character",
        text="Connections",
        color_discrete_sequence=[
            "#6E8CA0",
            "#B8C7D1",
            "#A6B5A0",
            "#C5A8AD",
            "#CDB79E",
            "#A59DBB"
        ]
    )

    fig.update_layout(
        showlegend=False,
        yaxis={"categoryorder": "total ascending"}
    )

    fig.update_layout(
        paper_bgcolor="#F8F7F2",
        plot_bgcolor="#F8F7F2",
        font_color="#2D3A40"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Relationship type distribution
    st.subheader("Relationship Distribution")

    relationship_counts = {}

    for relationship in latest_relationships.values():

        rtype = relationship["type"]

        if rtype in relationship_counts:
            relationship_counts[rtype] += 1
        else:
            relationship_counts[rtype] = 1

    if relationship_counts:

        relationship_df = pd.DataFrame({
            "Type": list(relationship_counts.keys()),
            "Count": list(relationship_counts.values())
        })

        pie = px.pie(
            relationship_df,
            names="Type",
            values="Count",
            hole=0.4
        )

        st.plotly_chart(
            pie,
            use_container_width=True
        )

    else:
        st.info("No relationships in this chapter.")

    # Character rankings
    st.subheader("Character Centrality Ranking")

    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )

    # Most connected characters
    if graph.number_of_edges() > 0:

        max_connections = df["Connections"].max()

        top_characters = df[
            df["Connections"] == max_connections
        ]["Character"].tolist()

        st.subheader("Most Connected Character")

        st.success(", ".join(top_characters))

        st.write(
            "Direct connections:",
            int(max_connections)
        )

    else:
        st.info("No connected characters yet.")

    st.subheader("Understanding the Statistics")

    st.write(
        "Degree Centrality: measures how directly "
        "connected a character is to other characters."
    )

    st.write(
        "Betweenness Centrality: measures how often "
        "a character connects other characters through "
        "shortest paths."
    )

    st.write(
        "Network Density: compares existing connections "
        "with all possible connections."
    )

    # Export statistics
    st.download_button(
        "Download Statistics (CSV)",
        df.to_csv(index=False).encode("utf-8"),
        file_name="story_statistics.csv",
        mime="text/csv"
    )
