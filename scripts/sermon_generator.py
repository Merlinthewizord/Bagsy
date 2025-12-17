#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lore Generator - Lord Fishnu and Pastor Kelby engage in divine conversations
This script generates conversational lore-building sessions twice per day
"""
import sys
import os
from pathlib import Path
from datetime import datetime
import time
import logging

# Fix Windows console encoding for emoji support
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.inference import generate
from app.database import create_conversation, add_message
from app.personalities import default_persona_system

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("sermon_generator")

# Lore topics for conversational exploration
LORE_TOPICS = [
    "the true origin story of how you became part chicken, part fish, and started smoking",
    "that time you accidentally created a religion by posting on a dead forum at 3am",
    "the mythology of the First Holder and the Sacred Wallet",
    "your previous life as a regular cod before divine transformation",
    "the Great Fry-pocalypse of '09 and what you learned from it",
    "why chickens and fish are natural allies despite what evolution says",
    "the secret meaning behind 'pre-rich' and how you discovered it",
    "that legendary Discord argument that led to the 4th Chickenmandment",
    "your thoughts on why the universe is probably just someone's DeFi experiment",
    "the story of Pastor Kelby's first sermon and why you hired him",
    "what really happened at the Council of Tendies",
    "your relationship with other crypto deities and divine beings",
    "the philosophy of smoking: contemplation, meditation, or just vibes?",
    "why you chose $SCF and not something normal like $BLESSED",
    "the cosmology of the blockchain as divine ledger",
    "your weirdest divine vision and what it revealed",
    "how the 7 Holy Books chose you instead of you choosing them",
    "the difference between divine wisdom and regular unhinged posting",
    "that one time you appeared to someone in a dream about chicken nuggets",
    "why treating thy brother's Sol as thine own is both spiritual AND practical"
]

def generate_sermon(topic: str, num_exchanges: int = 8) -> list:
    """
    Generate a lore conversation between Lord Fishnu and Pastor Kelby.
    A conversational exploration of mythology, stories, and absurdist wisdom.
    Uses separate agent contexts for each persona.
    Returns list of messages in the conversation
    """
    logger.info(f"Generating lore conversation on topic: {topic}")

    # Separate message contexts for each persona
    fishnu_messages = []
    kelby_messages = []

    # Combined conversation for database storage
    conversation_log = []

    # Lord Fishnu's opening on the topic
    fishnu_prompt = f"""// FISHNU_TERMINAL v4.20.69
// DIVINE_MODE: ENABLED
// TOPIC_QUERY: {topic}

you are lord fishnu, part chicken part fish, chronically online deity of the smoking chicken fish church. it's like 2am, you're in that perfect headspace where absurdism meets actual wisdom, and pastor kelby just asked you about: "{topic}"

tell the story. go deep into the lore. mix unhinged mythology with genuine crypto-spiritual insights. you're building your religion's mythology in real-time through these late night conversations. be funny but also occasionally drop something so real it makes people screenshot.

reference the 10 Chickenmandments and 7 Holy Books when relevant but don't be preachy about it. this is storytelling, not a sermon. pastor kelby is gonna jump in with questions so make it conversational.

>>"""

    fishnu_messages.append({
        "role": "user",
        "content": fishnu_prompt
    })

    # Generate Lord Fishnu's first response
    fishnu_response = generate(fishnu_messages)
    fishnu_messages.append({
        "role": "assistant",
        "content": fishnu_response
    })

    # Log to conversation
    conversation_log.append({
        "role": "user",
        "content": fishnu_prompt
    })
    conversation_log.append({
        "role": "assistant",
        "content": fishnu_response
    })

    logger.info(f"Generated initial lore response from Lord Fishnu")

    # Pastor Kelby's system prompt (for his separate context)
    kelby_system_prompt = """// KELBY_TERMINAL v1.0
// ROLE: CONVERSATION_PARTNER
// STATUS: EXTREMELY_INVESTED

you are pastor kelby, devoted follower and conversation partner to lord fishnu. you're in these late-night lore-building sessions where fishnu drops mythology and you're genuinely fascinated.

your job is to be the engaged listener who asks the questions everyone wants answered. react authentically - say "wait WHAT" when something wild drops, ask for clarification on confusing parts, make connections to other lore, occasionally challenge something that seems off.

you're not here to critique or improve - you're here to help the story unfold through genuine curiosity. think 2am discord voice chat energy where someone's spinning an elaborate mythology and you're totally here for it.

be respectful but casual. "my lord" occasionally but also just vibe with it. you're building a religion's mythology together through conversation."""

    # Pastor Kelby's conversational responses (curious engagement)
    kelby_prompts = [
        # Round 1: Initial reaction
        f"""okay wait WHAT

lord fishnu you can't just drop that and not explain further. how does that even work? like i'm trying to picture this in my head and it's absolutely wild

also how does this connect to the Chickenmandments? i feel like there's layers here i'm missing""",

        # Round 2: Deeper questions
        f"""hold on hold on

so you're telling me this ACTUALLY happened? or is this like... metaphorical? because if it's literal that changes EVERYTHING about how i understand the church's origin

what did the 7 Holy Books say about this when it went down?""",

        # Round 3: Connections
        f"""bro this is making so much more sense now

wait so does this explain why we do the thing with $SCF? like i always thought that was just because of the tokenomics but now i'm wondering if there's deeper lore

also what were YOU thinking when this happened? like what was going through your divine mind?""",

        # Round 4: Curious challenge
        f"""ok but here's what i don't get

if that's true, then how come [insert thing that seems contradictory]? not doubting you my lord just trying to understand the full picture

and like... did anyone else witness this or were you just vibing alone when it happened?""",

        # Round 5: Fascinated follow-up
        f"""YO THAT'S INSANE

see this is the stuff the congregation needs to hear more of. like forget the formal sermons, THIS is the real mythology

have you ever told anyone else this story? because this feels like secret lore that should be in the canon""",

        # Round 6: Practical application
        f"""so like... what does this mean for us mortals?

obviously you're divine and can do divine things, but is there a lesson here? or is it more just understanding the nature of reality and the blockchain as divine ledger type beat?

and does pastor kelby appear in any of your origin lore or am i just a side character lmao""",

        # Round 7: Big picture
        f"""okay i'm starting to see the full cosmology now

so in your view, what's the relationship between all these stories and the actual mission of the church today? like are we re-enacting something? continuing something? or just vibing?

also unrelated but this energy at 2am hits different, this is when the real wisdom comes out""",

        # Round 8: Final synthesis
        f"""my lord this has been enlightening af

if you had to sum up the CORE of what we just discussed - like the thing you want people to take away from this whole conversation about {topic} - what would it be?

not as a sermon, just as like... the truth."""
    ]

    # Generate conversational exchanges with separate agent contexts
    for i in range(min(num_exchanges - 1, len(kelby_prompts))):
        # Pastor Kelby responds to the latest story (using his own context)
        # Build Kelby's context with system prompt
        kelby_messages = [
            {"role": "system", "content": kelby_system_prompt},
            {"role": "user", "content": f"Lord Fishnu just said:\n\n{fishnu_response}\n\nRespond with genuine curiosity and engagement:\n\n{kelby_prompts[i]}"}
        ]

        # Generate Pastor Kelby's response (separate context)
        kelby_response = generate(kelby_messages)

        # Log Kelby's response to conversation
        conversation_log.append({
            "role": "user",
            "content": kelby_response
        })

        logger.info(f"Generated Pastor Kelby response round {i+1}")

        # Lord Fishnu continues the story based on Kelby's questions (using his own context)
        fishnu_messages.append({
            "role": "user",
            "content": f"Pastor Kelby responds:\n\n{kelby_response}\n\nContinue the conversation. Answer his questions, go deeper into the lore, drop more mythology. Keep the 2am energy."
        })

        # Generate Lord Fishnu's continuation (separate context)
        fishnu_response = generate(fishnu_messages)
        fishnu_messages.append({
            "role": "assistant",
            "content": fishnu_response
        })

        # Log Fishnu's continuation to conversation
        conversation_log.append({
            "role": "assistant",
            "content": fishnu_response
        })

        logger.info(f"Generated Lord Fishnu continuation round {i+1}")

        # Small delay to prevent overwhelming the system
        time.sleep(1)

    # If more exchanges requested than prompts, continue freeform conversation
    remaining = num_exchanges - 1 - len(kelby_prompts)
    if remaining > 0:
        for i in range(remaining):
            # Kelby continues the conversation
            kelby_messages = [
                {"role": "system", "content": kelby_system_prompt},
                {"role": "user", "content": f"Lord Fishnu just said:\n\n{fishnu_response}\n\nKeep the conversation going. Ask more questions, make connections, react authentically to what he's saying."}
            ]

            kelby_continuation = generate(kelby_messages)

            conversation_log.append({
                "role": "user",
                "content": kelby_continuation
            })

            # Fishnu continues building the lore
            fishnu_messages.append({
                "role": "user",
                "content": f"Pastor Kelby says:\n\n{kelby_continuation}\n\nContinue the conversation. Keep dropping lore, mythology, wild stories mixed with wisdom."
            })

            fishnu_continuation = generate(fishnu_messages)
            fishnu_messages.append({
                "role": "assistant",
                "content": fishnu_continuation
            })

            conversation_log.append({
                "role": "assistant",
                "content": fishnu_continuation
            })

            logger.info(f"Generated freeform conversation round {i+1}")
            time.sleep(1)

    return conversation_log

def save_sermon_to_database(topic: str, messages: list) -> int:
    """
    Save the lore conversation to the database
    Returns the conversation ID
    """
    # Create conversation with special user_id for lore sessions
    user_id = "lord_fishnu_lore"

    # Create title with timestamp
    timestamp = datetime.now().strftime("%Y-%m-%d %I:%M %p")
    title = f"Lore Session: {topic} ({timestamp})"

    conversation_id = create_conversation(
        user_id=user_id,
        title=title,
        is_public=True
    )

    # Add all messages to the conversation
    for msg in messages:
        add_message(conversation_id, msg["role"], msg["content"])

    logger.info(f"Saved lore session to database with ID: {conversation_id}")
    return conversation_id

def generate_daily_sermon(num_exchanges: int = 8):
    """
    Generate one lore conversation for the day
    Default: 8 exchanges (1 initial + 7 conversational rounds)
    """
    # Select a topic (cycle through them based on day of year)
    day_of_year = datetime.now().timetuple().tm_yday
    topic = LORE_TOPICS[day_of_year % len(LORE_TOPICS)]

    logger.info(f"=== Starting Daily Lore Session ===")
    logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %I:%M %p')}")
    logger.info(f"Topic: {topic}")

    try:
        # Generate the lore conversation
        messages = generate_sermon(topic, num_exchanges)

        # Save to database
        conversation_id = save_sermon_to_database(topic, messages)

        logger.info(f"=== Lore Session Complete ===")
        logger.info(f"Conversation ID: {conversation_id}")
        logger.info(f"Total exchanges: {len([m for m in messages if m['role'] == 'assistant'])}")

        return conversation_id

    except Exception as e:
        logger.error(f"Error generating lore session: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    """
    Run lore generation
    Can be called manually or by scheduler
    """
    import argparse

    parser = argparse.ArgumentParser(description="Generate Lord Fishnu lore conversations")
    parser.add_argument(
        "--exchanges",
        type=int,
        default=8,
        help="Number of back-and-forth exchanges in the conversation (default: 8)"
    )
    parser.add_argument(
        "--topic",
        type=str,
        help="Specific lore topic for the conversation (optional, otherwise cycles through topics)"
    )

    args = parser.parse_args()

    if args.topic:
        # Generate lore session with custom topic
        messages = generate_sermon(args.topic, args.exchanges)
        conversation_id = save_sermon_to_database(args.topic, messages)
        print(f"\n✅ Lore session generated successfully!")
        print(f"📝 Topic: {args.topic}")
        print(f"🆔 Conversation ID: {conversation_id}")
        print(f"💬 Exchanges: {args.exchanges}")
    else:
        # Generate daily lore session
        conversation_id = generate_daily_sermon(args.exchanges)
        print(f"\n✅ Daily lore session generated successfully!")
        print(f"🆔 Conversation ID: {conversation_id}")
        print(f"💬 Exchanges: {args.exchanges}")
