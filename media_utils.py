MEDIA_TYPES = [
    "Book / Novel",
    "Manga / Webtoon",
    "Drama",
    "TV Series",
    "Anime",
    "Movie"
]


def get_media_type(story):

    return story.get(
        "media_type",
        "Book / Novel"
    )


def get_progress_label(story):

    media_type = get_media_type(story)

    if media_type in [
        "Drama",
        "TV Series",
        "Anime"
    ]:
        return "Episode"

    elif media_type == "Movie":
        return "Progress (%)"

    return "Chapter"


def get_total_label(story):

    if get_media_type(story) == "Movie":
        return "Total Progress (%)"

    return "Total " + get_progress_label(story) + "s"


def get_creator_label(story):

    if get_media_type(story) in [
        "Book / Novel",
        "Manga / Webtoon"
    ]:
        return "Author"

    return "Director / Creator"


def format_progress(story, value):

    if get_media_type(story) == "Movie":
        return f"{value}%"

    return f"{get_progress_label(story)} {value}"

# Get saved reading or watching progress
def get_saved_progress(story):

    total = max(
        1,
        int(story.get("total_chapters", 1))
    )

    current = int(
        story.get("current_progress", 0)
    )

    return max(0, min(current, total))