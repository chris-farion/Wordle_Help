from initialize import *
debug = False

def print_index_info(letters):
    print(f"\t1\t\t2\t\t3\t\t4\t\t5\t\tT")
    for key in letters.letters[0].keys():
        string = f"{key}\t"
        for index in range(len(letters.letters)):
            string += f"{letters.letters[index][key]}\t\t"
        print(string)

if __name__ == "__main__":
    #print(f"✅❌❕")
    if not debug:
        entry_point = "terminal"
        Wordle(entry_point)
    else:
        w = Wordle("gui")
        w.avail_letters.collect_data(w.all_words)
        for index in range(len(w.avail_letters.letters)):
            mean,stdev = stats(w.avail_letters.letters[index])
            w.avail_letters.letters[index] = normalize(w.avail_letters.letters[index],mean,stdev)
        dict_sorted = dict(sorted(w.scores.items(), key=lambda item: item[1],reverse=True))
        w.avail_letters.letters.append(dict_sorted)
        print_index_info(w.avail_letters)
        print()
        suggestions = w.avail_letters.form_tree(w.all_words,w.avail_letters.letters,24)
        print_top_answers(suggestions.root)
        suggestions = formulate_tree(w.all_words,w.scores,24)
        print()
        print_top_answers(suggestions.root)
