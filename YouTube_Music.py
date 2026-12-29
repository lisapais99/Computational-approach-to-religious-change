# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 14:51:39 2026

@author: lisa
"""

#Collecting data------------

def collect_songs_ytm(search_term, filter="songs", limit=1000):
    """
    Takes search term (str) as positional parameter, filter as keyword parameter (default="songs"), and limit as keyword parameter (default=1000).
    Uses (onofficial) YouTube Music API to collect songs that correspond to search term. 
    Returns dict with song id (key) and information about song (value) 
    """
    from ytmusicapi import YTMusic
    ytmusic = YTMusic()
    song_info=ytmusic.search(search_term, filter=filter, limit=limit)
    list_ids=[]
    for el in song_info:
        song_id=el["videoId"]
        list_ids.append(song_id)
    md_songs=dict()
    for el in list_ids:
        info=ytmusic.get_song(el)
        md_songs[el]=info
    info_songs=dict()  
    for k,v in md_songs.items():
        vidid=k
        dps=dict()
        dps["title"]=v["videoDetails"]["title"]
        dps["length"]=v["videoDetails"]["lengthSeconds"]
        dps["viewcount"]=v["videoDetails"]["viewCount"]
        dps["author"]=v["videoDetails"]["author"]
        if "availableCountries" in v["microformat"]["microformatDataRenderer"].keys():
            dps["countries"]=v["microformat"]["microformatDataRenderer"]["availableCountries"] 
        else:
            dps["countries"]=[]
        dps["publish_date"]=v["microformat"]["microformatDataRenderer"]["publishDate"]
        dps["upload_date"]=v["microformat"]["microformatDataRenderer"]["uploadDate"]
        dps["category"]=v["microformat"]["microformatDataRenderer"]["category"]
        info_songs[vidid]=dps
    return info_songs

def random_sample_ytm(info_songs, sample_size=20):
    """
    Takes dict with song id (key) and song info(value) as positional parameter and sample size as key words parameter (default=20). Returns list with song titles that has the size of the given sample size.
    """
    import random
    random_songs_ytm=[]
    list_ids=[]
    for k,v in info_songs.items():
        list_ids.append(k)
    random_ytm=random.sample(list_ids,sample_size)
    for el in random_ytm:
        title=id_to_title_ytm(el, info_songs)
        random_songs_ytm.append(title)
    return random_songs_ytm

#Processing data------------
 
    
def id_to_title_ytm(dict_id, info_songs):
    """
    Takes dict with song info and video ID as input. 
    Returns title of song. 
    """
    title=info_songs[dict_id]["title"]
    return title

def clean_songs_ytm(info_songs, target_words=[], country="NL"):
    """
    Takes dict with song info as positional parameter, and list with target words (defaukt=[]) and target country (default="NL") as keyword parameters.
    Returns dict with only songs that are available in the target country and that include at least one of the target words in their titles.
    """
    cl_songs_ytm=dict()
    for k,v in info_songs.items():
        countries=v["countries"]
        if "NL" in countries:
            title=v["title"]
            for el in target_words:
                if el in title.lower():
                    cl_songs_ytm[k]=v
                else:
                    continue
        else:
            continue
    return cl_songs_ytm   

def docs_ytm(info_songs):
    """
    Takes dict with song id (key) and song info (value) as input. Returns list of titles.
    """
    docs=[]
    for k,v in info_songs.items():
        title=v["title"]
        docs.append(title)
    return docs

#Analysing data

def years_ytm(info_songs):
    """
    Takes dict with song id (key) and song info (value) as input. Returns list of years in which YTM songs have been published.
    """
    years=[]
    for k,v in info_songs.items():
        date=(v["publish_date"])
        year=date[:4]
        years.append(int(year))
    return years

def count_pos(docs, exclude=[], language_model="nl_core_news_md"):
    """
    Takes list of strings as positional parameter, list of words (str) to exclude as keyword parameter (default=[]), and language model supported by spaCy as keyword parameter (default is Dutch-medium). 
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


#Visualising data----------------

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
    
def plot_years_ytm(years, name_figure):
    """
    Takes list of years and title of figure as input. Visualises distribution of years of publication in boxplot format.
    """
    import matplotlib.pyplot as plt
    plt.figure(figsize =(6,6))
    plt.boxplot(years)
    plt.xticks([])
    plt.title(name_figure, fontsize=14)
    plt.ylabel("Years", fontsize=14)
    plt.tight_layout()
    plt.show()
    return







    
