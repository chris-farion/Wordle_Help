from initialize import *

debug = True

if __name__ == "__main__":
    #print(f"✅❌❕")
    if not debug:
        entry_point = "terminal"
        Wordle(entry_point)
    else:
        debug = Wordle("debug")
        ii = Index_Info()
        ii.collect_data(debug.active_words)
        print(ii)
        debug.eliminate("vakil","nnnwn")
        debug.eliminate("rents","wwwwn")
        debug.suggest()
        ii.collect_data(debug.active_words)
        print(ii)

#https://wordlearchive.com/373
#Suggest error below
#vakil nnnwn
#rents wwwwn
#inert yyyyy
