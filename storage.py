import json
from pathlib import Path
from uuid import uuid4
import shutil


# Data storage location
DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_FILE = DATA_DIR / "stories.json"
DEMO_DIR = Path(__file__).resolve().parent / "demo_data"


# Initialize sample stories on first launch
def initialize_demo_data():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if DATA_FILE.exists():
        return

    demo_file = DEMO_DIR / "stories.json"

    if not demo_file.exists():
        return

    for folder in ["character_images", "story_covers"]:

        source = DEMO_DIR / folder
        destination = DATA_DIR / folder

        if source.exists():

            shutil.copytree(
                source,
                destination,
                dirs_exist_ok=True
            )

    shutil.copy2(demo_file, DATA_FILE)

# Load saved stories
def load_stories():

    initialize_demo_data()

    if not DATA_FILE.exists():
        return []

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        return json.load(file)

# Save stories
def save_stories(stories):
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    temp_file = DATA_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(
            stories,
            file,
            indent=4,
            ensure_ascii=False
        )

    temp_file.replace(DATA_FILE)


# Create a new story
def create_story(
    title,
    author,
    genre,
    description,
    chapters,
    media_type="Book / Novel"
):

    return {
        "id": str(uuid4()),
        "title": title,
        "author": author,
        "genre": genre,
        "description": description,
        "media_type": media_type,
        "total_chapters": (
            100 if media_type == "Movie"
            else chapters
        ),
        "current_progress": 0,
        "characters": [],
        "relationships": [],
        "events": []
    }


# Find a story by ID
def get_story(stories, story_id):

    for story in stories:
        if story["id"] == story_id:
            return story

    return None


# Delete a story
def delete_story(stories, story_id):

    return [
        story for story in stories
        if story["id"] != story_id
    ]


# Create a new character
def create_character(
    name,
    role,
    description,
    first_chapter,
    personality,
    color,
    image=""
):

    return {
        "id": str(uuid4()),
        "name": name,
        "role": role,
        "description": description,
        "first_chapter": first_chapter,
        "personality": personality,
        "color": color,
        "image": image
    }

# Find a character by ID
def get_character(story, character_id):

    for character in story["characters"]:
        if character["id"] == character_id:
            return character

    return None


# Delete a character and related relationships
def delete_character(story, character_id):

    story["characters"] = [
        character
        for character in story["characters"]
        if character["id"] != character_id
    ]

    story["relationships"] = [
        relationship
        for relationship in story["relationships"]
        if relationship["source"] != character_id
        and relationship["target"] != character_id
    ]

