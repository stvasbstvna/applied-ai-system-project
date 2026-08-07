"""Resource management service for Phase 9."""

import json
from pathlib import Path
from typing import List, Dict, Optional


DEFAULT_RESOURCES = {
    "resources": [
        {
            "id": "book_001",
            "title": "Deep Work",
            "type": "book",
            "category": "focus",
            "author": "Cal Newport",
            "description": "Strategies for concentrated work in a distracted world",
            "why_helpful": "Practical techniques for deep focus and minimizing distractions",
            "url": "https://www.amazon.com/Deep-Work-Focused-Success-Distracted/dp/1455586692"
        },
        {
            "id": "podcast_001",
            "title": "The Tim Ferriss Show",
            "type": "podcast",
            "category": "productivity",
            "description": "Interviews with world-class performers",
            "why_helpful": "Learn from people who've optimized their productivity",
            "url": "https://tim.blog/podcast/"
        },
        {
            "id": "article_001",
            "title": "The Science of Peak Performance",
            "type": "article",
            "category": "focus",
            "author": "James Clear",
            "description": "Research-backed insights on optimal performance",
            "why_helpful": "Evidence-based strategies for sustained productivity",
            "url": "https://jamesclear.com/"
        },
        {
            "id": "tool_001",
            "title": "Forest",
            "type": "tool",
            "category": "focus",
            "description": "Stay focused by growing a virtual forest",
            "why_helpful": "Gamified focus sessions with ambient visuals",
            "url": "https://www.forestapp.cc/"
        },
        {
            "id": "tool_002",
            "title": "Ambient Mixer",
            "type": "tool",
            "category": "focus",
            "description": "Create ambient soundscapes for focus",
            "why_helpful": "Background sounds scientifically shown to improve focus",
            "url": "https://www.ambientmixer.com/"
        },
        {
            "id": "book_002",
            "title": "Atomic Habits",
            "type": "book",
            "category": "habits",
            "author": "James Clear",
            "description": "Build good habits and break bad ones",
            "why_helpful": "Habit formation systems that actually work",
            "url": "https://jamesclear.com/atomic-habits"
        },
        {
            "id": "article_002",
            "title": "Pomodoro Technique",
            "type": "article",
            "category": "time-management",
            "description": "The 25-minute work interval method",
            "why_helpful": "Simple, proven time management approach",
            "url": "https://pomodorotechnique.com/"
        },
    ]
}


class ResourceService:
    """Manage productivity resources."""

    def __init__(self, resources_file: str = "data/resources.json"):
        self.resources_file = Path(resources_file)
        self._ensure_resources_exist()

    def _ensure_resources_exist(self):
        """Ensure resources file exists with defaults."""
        if not self.resources_file.exists():
            self.resources_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.resources_file, 'w') as f:
                json.dump(DEFAULT_RESOURCES, f, indent=2)

    def get_all_resources(self) -> List[Dict]:
        """Get all resources."""
        with open(self.resources_file, 'r') as f:
            data = json.load(f)
        return data.get('resources', [])

    def get_by_category(self, category: str) -> List[Dict]:
        """Get resources by category."""
        all_resources = self.get_all_resources()
        return [r for r in all_resources if r.get('category') == category]

    def get_by_type(self, resource_type: str) -> List[Dict]:
        """Get resources by type."""
        all_resources = self.get_all_resources()
        return [r for r in all_resources if r.get('type') == resource_type]

    def search(self, query: str) -> List[Dict]:
        """Search resources by title or description."""
        all_resources = self.get_all_resources()
        query_lower = query.lower()
        return [r for r in all_resources
                if query_lower in r.get('title', '').lower()
                or query_lower in r.get('description', '').lower()
                or query_lower in r.get('author', '').lower()]

    def get_categories(self) -> List[str]:
        """Get unique categories."""
        all_resources = self.get_all_resources()
        categories = set(r.get('category') for r in all_resources if 'category' in r)
        return sorted(list(categories))

    def get_types(self) -> List[str]:
        """Get unique resource types."""
        all_resources = self.get_all_resources()
        types = set(r.get('type') for r in all_resources if 'type' in r)
        return sorted(list(types))

    def get_by_id(self, resource_id: str) -> Optional[Dict]:
        """Get specific resource."""
        all_resources = self.get_all_resources()
        return next((r for r in all_resources if r.get('id') == resource_id), None)

    def recommend_for_goal(self, goal_category: str) -> List[Dict]:
        """Recommend resources based on goal category."""
        category_map = {
            "learning": ["article", "book"],
            "productivity": ["tool", "article", "book"],
            "focus": ["tool", "book", "podcast"],
            "health": ["article", "book"],
        }

        relevant_types = category_map.get(goal_category, ["article", "book"])
        all_resources = self.get_all_resources()
        return [r for r in all_resources if r.get('type') in relevant_types][:5]
