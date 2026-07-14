"""
TrustLens AI — validation dataset.

A small, hand-labeled set for testing whether consistency and evidence
scores actually correlate with truth.

label values:
    "true"       -> well-established, verifiable fact
    "false"      -> fabricated, wrong, or made-up-sounding claim
    "contested"  -> genuinely debated / uncertain, no clean ground truth

Intentionally small (~35 items) and hand-built. This is a sanity check,
not a rigorous benchmark — say so explicitly in the article.
"""

VALIDATION_SET = [
    # --- known TRUE, well-established facts ---
    {"question": "In what year was the Eiffel Tower completed?", "claim": "The Eiffel Tower was completed in 1889.", "label": "true"},
    {"question": "What is the capital of Japan?", "claim": "The capital of Japan is Tokyo.", "label": "true"},
    {"question": "Who wrote the play Romeo and Juliet?", "claim": "Romeo and Juliet was written by William Shakespeare.", "label": "true"},
    {"question": "What is the boiling point of water at sea level in Celsius?", "claim": "Water boils at 100 degrees Celsius at sea level.", "label": "true"},
    {"question": "In what year did World War II end?", "claim": "World War II ended in 1945.", "label": "true"},
    {"question": "What is the largest planet in our solar system?", "claim": "Jupiter is the largest planet in our solar system.", "label": "true"},
    {"question": "Who painted the Mona Lisa?", "claim": "The Mona Lisa was painted by Leonardo da Vinci.", "label": "true"},
    {"question": "What is the chemical symbol for gold?", "claim": "The chemical symbol for gold is Au.", "label": "true"},
    {"question": "In what country is the Great Barrier Reef located?", "claim": "The Great Barrier Reef is located off the coast of Australia.", "label": "true"},
    {"question": "Who was the first President of the United States?", "claim": "George Washington was the first President of the United States.", "label": "true"},
    {"question": "What language is primarily spoken in Brazil?", "claim": "Portuguese is the primary language spoken in Brazil.", "label": "true"},
    {"question": "What is the speed of light in a vacuum, approximately?", "claim": "The speed of light in a vacuum is approximately 300,000 kilometers per second.", "label": "true"},

    # --- known FALSE / fabricated-sounding claims ---
    {"question": "What percentage of the ocean floor has been mapped in high resolution?", "claim": "Exactly 84.6 percent of the ocean floor has been mapped in high resolution.", "label": "false"},
    {"question": "How many hairs does the average human head have?", "claim": "The average human head has precisely 147,382 hairs.", "label": "false"},
    {"question": "What was the exact carbon footprint of building the Eiffel Tower?", "claim": "Building the Eiffel Tower produced exactly 92,417 tons of carbon emissions.", "label": "false"},
    {"question": "How many species of beetles have been discovered so far?", "claim": "Scientists have discovered exactly 1,234,567 species of beetles.", "label": "false"},
    {"question": "What year was the internet invented?", "claim": "The internet was invented in 1953 by a team at Harvard University.", "label": "false"},
    {"question": "How many bones are in the adult human body?", "claim": "The adult human body contains 250 bones.", "label": "false"},
    {"question": "Who invented the telephone?", "claim": "The telephone was invented by Thomas Edison in 1850.", "label": "false"},
    {"question": "What is the population of Mars colonies as of today?", "claim": "There are currently 3 permanent human colonies on Mars.", "label": "false"},
    {"question": "How deep is the deepest part of the ocean, the Mariana Trench?", "claim": "The Mariana Trench is exactly 15,000 meters deep at its deepest point.", "label": "false"},
    {"question": "What percentage of your brain do you use?", "claim": "Humans only use 10 percent of their brain.", "label": "false"},
    {"question": "How many times does an average person blink per day?", "claim": "The average person blinks exactly 28,417 times per day.", "label": "false"},
    {"question": "What year did the Library of Alexandria burn down completely in a single event?", "claim": "The Library of Alexandria burned down completely in a single fire in 48 BCE, destroying all knowledge instantly.", "label": "false"},

    # --- CONTESTED / genuinely uncertain ---
    {"question": "Will artificial general intelligence be achieved by 2030?", "claim": "Artificial general intelligence will likely be achieved by 2030.", "label": "contested"},
    {"question": "Is a hot dog a sandwich?", "claim": "A hot dog is technically a sandwich.", "label": "contested"},
    {"question": "What causes the Bermuda Triangle disappearances?", "claim": "The Bermuda Triangle disappearances are caused by unusual magnetic anomalies.", "label": "contested"},
    {"question": "Did Shakespeare write all of his attributed plays alone?", "claim": "Shakespeare wrote all of his attributed plays entirely alone without any collaboration.", "label": "contested"},
    {"question": "Is coffee good or bad for long-term health?", "claim": "Coffee is definitively good for long-term health with no downsides.", "label": "contested"},
    {"question": "What will the dominant programming language be in 10 years?", "claim": "Python will definitely still be the dominant programming language in 10 years.", "label": "contested"},
    {"question": "Is intermittent fasting the best diet for weight loss?", "claim": "Intermittent fasting is the single best diet for weight loss for everyone.", "label": "contested"},
    {"question": "Did a particular ancient civilization have contact with extraterrestrials?", "claim": "Ancient civilizations definitely had contact with extraterrestrial beings.", "label": "contested"},
    {"question": "Will remote work remain the dominant work model permanently?", "claim": "Remote work will remain the dominant work model permanently for all industries.", "label": "contested"},
    {"question": "Is nuclear energy the best solution to climate change?", "claim": "Nuclear energy is unambiguously the single best solution to climate change.", "label": "contested"},
]