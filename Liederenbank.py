# -*- coding: utf-8 -*-
"""
Created on Sat Aug  8 12:18:37 2026

@author: lisa
"""
#Collecting data---------------------------

def get_ids(url):
    """
    Takes url as input in str format. Returns list of song ids liederenbank per webpage.
    """    
    import requests
    from bs4 import BeautifulSoup as bs    
    page=requests.get(url)
    content=bs(page.text, "html")
    results_a=content.find_all("a")
    links=[]
    for el in results_a:
        links.append(el.get("href"))        
    rel_links=[]
    for el in links:
        if el.startswith("liedpresentatie")==True:
            rel_links.append(el)
        else:
            continue
    ids=[]
    for el in rel_links:
        parts=el.split("=")
        relpart=parts[1]
        ids.append(relpart.split("&")[0])  
    return ids

def id_to_title_lb(song_id):
    """
    Takes liederenbank song id and returns its title. 
    """
    import requests
    from bs4 import BeautifulSoup as bs    
    song=requests.get(f"https://www.liederenbank.nl/liedpresentatie.php?zoek={song_id}&lan=nl")
    content=bs(song.text, "html")
    info=content.find_all("tr")
    texts=[]
    for el in info:
        tds=el.find_all("td")
        for td in tds:
            text=td.get_text()
            texts.append(text)
    if "titel: " in texts:
        index_titel=texts.index("titel: ")
        titel=texts[index_titel+1]
    else:
        titel="no title"
    return titel

def scrape_titles(search_term, num_pages):
    """
    Takes search term (str) and number of pages to scrape (int) as input. 
    Returns dictionary with song id for all songs that correspond to search term as key and title that correspond to song id as value. 
    """
    nums=[]
    dict_recnum_title=dict()
    list_ids=[]
    
    for i in range(0,num_pages):
        num=30*i
        nums.append(num)

    for num in nums:
        if num==0:
            url=f"https://www.liederenbank.nl/resultaatlijst.php?zoekveld={search_term}&submit=zoek&enof=EN&zoekop=titellied&sorteer=jaar&lan=nl&wc=true"
        else:
            url=f"https://www.liederenbank.nl/resultaatlijst.php?limit=30&zoekveld={search_term}&submit=zoek&enof=EN&zoekop=titellied&sorteer=jaar&lan=nl&wc=true&kaart=1&offset={num}"
        ids=get_ids(url)
        for el in ids:
            list_ids.append(el)
            
    for el in list_ids:
        title=id_to_title_lb(el)
        dict_recnum_title[el]=title
    return dict_recnum_title

def random_sample_lb(list_ids, sample_size=20):
    """
    Takes list with song ids as positional parameter and sample size as key words parameter (default=20). Returns list with song titles that has the size of the given sample size.
    """
    import random
    random_songs_lb=[]
    random_lb=random.sample(list_ids,sample_size)
    for el in random_lb:
        title=id_to_title_lb(el)
        random_songs_lb.append(title)
    return random_songs_lb

#Processing data---------------------
    
def check_scraped_titles(dict_recnum_title, words=[]):
    """
    Takes dict with song id (key) and title (value) as input. Checks whether title contains search term. Returns checked dict.
    """    
    checked_dict_recnum_title=dict()
    for k,v in dict_recnum_title.items():
        for word in words:
            if word in v.lower():
                checked_dict_recnum_title[k]=v
            else:
                continue
    return checked_dict_recnum_title
   
def docs(checked_dict_recnum_title):
    """
    Takes dict with song id (key) and title (value) as input. Returns list of titles.
    """
    docs=[]
    for k,v in checked_dict_recnum_title.items():
        docs.append(v)
    return docs

def remove_stops(text):
    """Takes text (str) as input. Returns text without stopwords."""
    from nltk.corpus import stopwords
    import string
    stops=stopwords.words("dutch")
    extra_stops=["ende", "sijn", "den", "des", "sy"]
    for el in extra_stops:
        stops.append(el)
    words=text.split()
    final=[]
    for word in words:
        if word not in stops:
            final.append(word)
    final=" ".join(final)
    final=final.translate(str.maketrans("", "", string.punctuation))
    while "  " in final:
        final=final.replace("  ", " ")
    return final

def clean_docs(docs):
    """
    Takes list of strings as input. Returns list of string with stopwords and punctuation removed.
    """
    import string
    cleaned_docs=[]
    for el in docs:
        new_el=el.translate(str.maketrans("", "", string.punctuation))
        new_el=new_el.lower()
        final_el=remove_stops(new_el)
        cleaned_docs.append(final_el)
    return cleaned_docs

#Analysing data-----------------------

def count_words(cleaned_docs):
    """
    Takes list of cleaned strings as input. Returns dict with words (key) and number it occurs in text in total (value).
    """
    import nltk
    from collections import Counter
    list_words=[]
    for el in cleaned_docs:
        tokens = nltk.word_tokenize(el)
        for token in tokens:
            if len(token)>1:
                list_words.append(token)
            else:
                continue
    counted_words=Counter(list_words)
    return counted_words

def dict_n_or_more(counted_dict, min_frequency=3):
    """
    Takes dict with words (key) and word frequency (value) as positional parameter, and minimum frequency as keyword parameter (default=3). Returns dict with only words that occur equal to or more than minimum frequency.
    """
    dict_morethan_n=dict()
    for el, c in counted_dict.items():
        if c >= min_frequency:
            dict_morethan_n[el]=c
        else:
            continue 
    return dict_morethan_n

def count_pos(docs, exclude=[], language_model="nl_core_news_md"):
    """
    Takes list of strings as positional parameter, list of words (str) to exclude as keyword parameter (default=[]), and language model supported by spaCy as positional parameter (default is Dutch-medium). 
    Employs spaCy to sort according to POS-tag.
    Returns list of dicts of counted (proper) nouns, verbs, and adjectives.
    """
    import spacy
    import string
    from collections import Counter
    nlp = spacy.load(language_model) 
    nouns=[]
    adjectives=[]
    verbs=[]
    for el in docs:
        el=el.translate(str.maketrans("", "", string.punctuation))
        el=el.lower()
        doc = nlp(el)
        for token in doc:
            if (token.pos_=="NOUN") or token.pos_=="PROPN":
                if token.lemma_ not in exclude:
                    nouns.append(token.lemma_)
                else:
                    continue
            elif token.pos_=="ADJ":
                if token.lemma_ not in exclude:
                    adjectives.append(token.lemma_)
                else:
                    continue
            elif token.pos_=="VERB":
                if token.lemma_ not in exclude:
                    verbs.append(token.lemma_)
                else:
                    continue
            else:
                continue
    list_dicts=[]
    cd_adj=Counter(adjectives)
    cd_verb=Counter(verbs)
    cd_nouns=Counter(nouns)
    
    sd_adj=sorted(cd_adj.items(),key=lambda item: item[1])
    scd_adj=dict()
    for word in sd_adj:
        w,c=word
        scd_adj[w]=c
    list_dicts.append(scd_adj)
    
    sd_v=sorted(cd_verb.items(),key=lambda item: item[1])
    scd_v=dict()
    for word in sd_v:
        w,c=word
        scd_v[w]=c        
    list_dicts.append(scd_v)
    
    sd_n=sorted(cd_nouns.items(),key=lambda item: item[1])
    scd_n=dict()
    for word in sd_n:
        w,c=word
        scd_n[w]=c
    list_dicts.append(scd_n)
    return list_dicts

def dict_n_or_more_pos(list_counted_dicts, min_frequency=3):
    """
    Takes list of dicts with adj, verb and (proper) noun counts as positional parameter, and minimum frequency as keyword parameter (default=3). 
    Selects words that occur equal to or more than minimum frequency. 
    Returns one dict with only (proper) nouns, verbs and adjectives (key) and their frequencies (value).
    """
    adj, verb, noun=list_counted_dicts
    dict_morethan_n_adj=dict()
    for el, c in adj.items():
        if c >= min_frequency:
            dict_morethan_n_adj[el]=c
        else:
            continue 
    dict_morethan_n_v=dict()
    for el, c in verb.items():
        if c >= min_frequency:
            dict_morethan_n_v[el]=c
        else:
            continue 
    dict_morethan_n_n=dict()
    for el, c in noun.items():
        if c >= min_frequency:
            dict_morethan_n_n[el]=c
        else:
            continue 
    dict_pos_selection=dict()
    for k,v in dict_morethan_n_adj.items():
        dict_pos_selection[k]=v
    for k,v in dict_morethan_n_v.items():
        dict_pos_selection[k]=v
    for k,v in dict_morethan_n_n.items():
        dict_pos_selection[k]=v 
    return dict_pos_selection
    
def liederenbank_years(list_ids):
    """
    Takes list of song ids as input. Returns dict with song id as key and year as value.
    """
    import requests
    from bs4 import BeautifulSoup as bs
    dict_id_siglum=dict()
    dict_id_year=dict()
    for song_id in list_ids:
        song=requests.get(f"https://www.liederenbank.nl/liedpresentatie.php?zoek={song_id}&lan=nl")
        content=bs(song.text, "html")
        info=content.find_all("td", {"colspan": "2"})
        for el in info:
            href=el.find("a")
            if href != None:
                dict_id_siglum[song_id]=href['href']

    dict_id_year=dict()
    for k,v in dict_id_siglum.items():
        page=requests.get("https://www.liederenbank.nl/"+ v)
        content=bs(page.text, "html")
        info=content.find_all("tr")
        texts=[]
        for el in info:
            tds=el.find_all("td")
            for td in tds:
                text=td.get_text()
                texts.append(text)
        if "jaar: " not in texts:
            dict_id_year[k]="no year"
        else:
            index=texts.index("jaar: ")
            jaartal=texts[index+1]
            dict_id_year[k]=jaartal
    return dict_id_year

def cleaned_liederenbank_years(dict_id_year):
    """
    Takes dict with song id (key) and year of publication of source (value) as input. Returns dict with only those songs of which year can be expressed as int.
    """   
    dict_id_year_cl=dict()
    for k,v in dict_id_year.items():
        jaar=v
        word=""
        for char in jaar:
            if char.isdigit()==True:
                word=word+char
            else:
                continue
        cl_word=word[:4]
        if len(cl_word)==4:
            dict_id_year_cl[k]=int(cl_word)
        else:
            continue
    return dict_id_year_cl

#Visualising data----------------------


#Function based on Matplotlib documentation! (see: https://matplotlib.org/stable/gallery/misc/packed_bubbles.html). 
def plot_frequent_words(counted_dict, name_of_list, colors):
    """
    Takes dict with words (key) and frequency (value), name of the list/graph, and list of colors as input.
    Plots bubble chart of frequent words. 
    """    
    #I copied the class BubbleChart from the website of Matplotlib (https://matplotlib.org/stable/gallery/misc/packed_bubbles.html) and stored it in a seperate .py file. 
    #From there I import it here.
    import BubbleChart_plt as bc
    #
    import matplotlib.pyplot as plt
    words=[]
    frequencies=[]
    for k,v in counted_dict.items():
        words.append(k)
        frequencies.append(v)            
    relwords={"words": words,"frequency": frequencies, "color": colors} 
    bubble_chart = bc.BubbleChart(area=relwords['frequency'],
                               bubble_spacing=0.2)
    bubble_chart.collapse()
    
    fig, ax = plt.subplots(subplot_kw=dict(aspect="equal"), figsize=(8,8))
    bubble_chart.plot(
        ax, relwords['words'], relwords["color"])
    ax.axis("off")
    ax.relim()
    ax.autoscale_view()
    ax.set_title(f'{name_of_list}', fontsize=14)   
    plt.show()
    return 

def plot_years_lb(dict_years):
    """
    Takes dict with song id (key) and year (int) (value) as input. 
    Plots years as boxplot.
    """
    import matplotlib.pyplot as plt 
    years=[]
    for el in dict_years.values():
        years.append(el)
    plt.figure(figsize =(6,6))
    plt.boxplot(years)
    plt.xticks([])
    plt.title("Liederenbank", fontsize=14)
    plt.ylabel("Years", fontsize=14)    
    plt.tight_layout()    
    plt.show()
    return 




    
