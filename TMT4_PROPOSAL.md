# Proposal for a members-only download of Town Meeting Time, Fourth Edition

## Decision requested

Would the authors and the Massachusetts Moderators Association (MMA) approve a pilot that makes *Town Meeting Time*, Fourth Edition (TMT4), available to moderator members through the members-only area of the MMA website?

The pilot would offer two official downloads for local use: an unencrypted PDF that preserves the printed pagination and an unencrypted plain-text file with printed page numbers marked. MMA would host the files and set the terms for member access and use with the rights holders’ approval.

## How members would use the files

Moderator members who use the Town Moderator’s Toolkit would download both files and place them in the local `tmt4/` folder. The toolkit’s reference skill can help them look up a term or procedural question and find the printed page to consult in the PDF. The files stay in the member’s private workspace, outside the public repository.

## Development use and training exclusion

The project’s author used a personal copy of TMT4 as a private reference to develop and test procedural lookup and printed-page citations. The author relied on fair use under 17 U.S.C. § 107 for that limited development and testing. The source files and book-derived reference files are excluded from this proposal, public project reports, and the public repository. The repository ignores the private reference folders, and a review of the available Git history found no tracked files in those folders. [Repository source policy](data/sources/tmt4.md) · [U.S. Copyright Office fair use guidance](https://www.copyright.gov/fair-use/more-info.html)

The project excludes TMT4 files and book-derived text from training or fine-tuning datasets for frontier models and other AI models. Testing a reference lookup uses the copy to answer a question and verify a page citation. If an AI service processes book content for a lookup, the service must be configured to exclude that content from training. Verification of historical provider-side exclusion requires contemporaneous account settings, applicable service terms, or written confirmation from the provider for the testing period. The Git review verifies repository handling. [OpenAI Codex data controls](https://help.openai.com/en/articles/7730893-data-controls-in-chatgpt)

## What the pilot would establish

The pilot would answer whether members can find and download both files through the MMA website, and whether the two formats make it easier to locate and verify a passage by printed page number. Brief feedback from participating moderators would give the authors and MMA a basis for deciding whether to continue offering the downloads.
