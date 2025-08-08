command_categories = {
    "open_ppt": ["open ppt", "open presentation", "ppt open", "open"],
    "close_ppt": ["close ppt", "close presentation"],
    "start_presentation": ["begin presentation", "launch ppt", "start presentation"],
    "end_presentation": ["end presentation", "stop presentation"],
    "next_slide": ["next slide", "next page"],
    "previous_slide": ["previous slide", "previous page"],
    "go_to_slide": ["go to slide"],
    "highlight_lines": ["highlight lines", "highlight line"],
    "highlight_word": ["highlight word"],
    "highlight_title": ["highlight title"],
    "active_mode": ["active mode"],
    "silent_mode": ["silent mode"],
    "read_slide": ["read slide", "speak slide", "read the slide", "read current slide"],
    "read_title": ["read title", "read heading", "read topic"]
}

def match_command_to_category(command):
    """
    Match a command to its category based on predefined variations.
    """
    for category, variations in command_categories.items():
        for variation in variations:
            if variation in command.lower():
                return category
    return None
