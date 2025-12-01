import re

def readfile1(fileName):
    """
    Reads a list of words from a text file.
    Keeps only words with length >= 3 and converts them to uppercase.
    Returns a list of cleaned words.
    """
    words = []
    with open(fileName, "r", encoding="utf-8") as file:
        for line in file:
            w = line.strip().upper()
            if len(w) >= 3:
                words.append(w)
    return words


def readfile2(fileName):
    """
    Reads a FASTA proteome file.
    Returns a dictionary where:
        - keys = protein IDs
        - values = protein sequences
    """
    dect = {}
    curr_id = None
    val = []

    with open(fileName, "r") as file:
        for line in file:
            line = line.strip()

            if line.startswith(">"):  # new protein
                if curr_id:
                    dect[curr_id] = "".join(val)
                curr_id = line.split()[0][1:]
                val = []
            else:
                val.append(line)

        # Save the last protein
        if curr_id:
            dect[curr_id] = "".join(val)

    return dect


def search(words, sequences):
    """
    Searches each word inside all protein sequences.
    Returns a dictionary: {word: number_of_sequences_found_in}
    """
    res = {}

    for word in words:
        count = 0
        pattern = re.compile(word)

        for seq in sequences.values():
            if pattern.search(seq):
                count += 1

        res[word] = count

    return res


def most_frequent(res):
    """
    Returns the (word, count) pair with the highest count.
    """
    return max(res.items(), key=lambda x: x[1])


def top_100_words(results):
    """
    Returns the top 100 most frequent words sorted descending.
    """
    sorted_list = sorted(results.items(), key=lambda x: x[1], reverse=True)
    return sorted_list[:100]
