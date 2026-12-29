# -*- coding: utf-8 -*-
"""
Created on Fri Aug 28 16:38:40 2026

@author: lisa
"""

#Collecting data-------------------------

def extract_ids_tmdb(bearer):
    """
    Takes authorization key (bearer) as input. 
    Finds all movies on TMDb and extracts movie ids.
    Returns list with movie ids.
    """
    import requests
    from datetime import datetime
    import pandas as pd
    start_date1 = datetime.strptime("1870-1-1", "%Y-%m-%d")
    date_list1 = pd.date_range(start_date1, periods=1980, freq='ME')
    months1=[]
    for el in date_list1:
        month=str(el.date())
        months1.append(month)       
    start_date2 = datetime.strptime("1870-2-1", "%Y-%m-%d")
    date_list2 = pd.date_range(start_date2, periods=1980, freq='ME')   
    months2=[]
    for el in date_list2:
        month=str(el.date())
        months2.append(month)
    dict_months_pages=dict()
    for month1, month2 in zip(months1, months2):
        url = f"https://api.themoviedb.org/3/discover/movie?include_adult=false&include_video=false&language=en-US&page=1&sort_by=original_title.asc&primary_release_date.gte={month1}&primary_release_date.lte={month2}"
        headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {bearer}"}
        response = requests.get(url, headers=headers)
        api_output=response.json()
        pages=api_output["total_pages"]
        dict_months_pages[month2]=pages
    lol_per_month=list()
    for month1, month2 in zip(months1, months2):
        for i in range(1,320):
            page=i
            if page <= int(dict_months_pages[month2]):
                url = f"https://api.themoviedb.org/3/discover/movie?include_adult=false&include_video=false&language=en-US&page={page}&sort_by=original_title.asc&primary_release_date.gte={month1}&primary_release_date.lte={month2}"
                headers = {
                "accept": "application/json",
                "Authorization": f"Bearer {bearer}"}
                response = requests.get(url, headers=headers)
                api_output=response.json()
                if "results" in api_output.keys():
                    list_per_month=api_output["results"]
                    lol_per_month.append(list_per_month)
                else:
                    print(month2, "- something weird going on here")
            else:
                break
    lod_movies=list()
    for el in lol_per_month:
        if el != []:
            for diction in el:
                lod_movies.append(diction)
        else:
            continue
    all_ids=[]
    for diction in lod_movies:
        id_movie=diction["id"]
        all_ids.append(id_movie)
    return all_ids

def extract_id_tmdb(movie_ids, bearer):
    """
    Takes list of movie ids and authorization key (bearer) as input. Returns dict with movie id (key) and info per movie (value).
    """
    import requests
    headers = {"accept": "application/json","Authorization": f"Bearer {bearer}"}
    dict_movie=dict()
    for i in movie_ids:
        api=f"https://api.themoviedb.org/3/movie/{i}"
        response=requests.get(api, headers=headers)
        api_output=response.json()
        dict_movie[i]=api_output
    return dict_movie

#Processing data--------------------------

def select_info(dict_id_movie):
    """
    Takes dict with movie id (key) and extracted movie info (value) as input. 
    Selects genres, title, original title, original language, release date and overview.
    Returns dict with movie id (str) as key and dict with selected movie info as value.
    """
    relevant_dict_tmdb=dict()
    for key, value in dict_id_movie.items():
        movid=str(key)
        movie_info=value
        rie=dict()        
        genres=list()
        for el in movie_info["genres"]:
            if "name" in el.keys():
                genres.append(el["name"])
            else:
                continue
        rie["genres"]=genres   
        rie["title"]=movie_info["title"]
        rie["original_title"]=movie_info["original_title"]
        rie["original_language"]=movie_info["original_language"]
        rie["release_date"]=movie_info["release_date"]
        rie["overview"]=movie_info["overview"]
        relevant_dict_tmdb[movid]=rie
    return relevant_dict_tmdb

def movie_selection(dict_info, query, exclude=[]):
    """
    Selects movies and returns dict with movie selection (movie id = key, movie info = value).
    Input parameters:
        (pos) dict_info: dict with all movie ids (keys) and movie ifno (values)
        (pos) query: keyword for selection
        (keyword) exclude: list of words to exclude from movie selection. Default is [].
    """
    dict_movies_query=dict()
    for key, value in dict_info.items():
        title=value["title"]
        overview=value["overview"]
        cont="yes"
        for el in exclude:
            if el in title.lower():
                cont="no"
            elif el in overview.lower():
                cont="no"
        if query in title.lower():
            if cont=="yes":
                dict_movies_query[key]=value
            else:
                continue
        elif query in overview.lower():
            if cont=="yes":
                dict_movies_query[key]=value
            else:
                continue
    return dict_movies_query
#checked, works

def collect_genres(tmdb_info):
    """
    Takes dict with id movie (key) and info about movie (value) as input. Returns dict with id movie as key and list of genres as value.
    """
    genres=dict()
    for key,value in tmdb_info.items():
        genre=value["genres"]
        genres[key]=genre
    return genres

def collect_release_years(movie_info):
    """
    Takes dict with movie id (key) and movie info (value).
    Returns list of years in which movies have been released.
    """
    release_years=[]
    for key, value in movie_info.items():
        date=value["release_date"]
        year=int(date[:4])
        release_years.append(year)
    return release_years

def count_genres(dict_genres):
    """
    Takes dict with id movie (key) and list of genres per movie (value) as input. 
    Returns sorted dict with counts per genre. 
    """
    from collections import Counter
    list_of_genres=[] 
    for el in dict_genres.values():
        for genre in el:
            list_of_genres.append(genre)
            dict_genres=dict(Counter(list_of_genres))
    sorted_genres=dict(sorted(dict_genres.items(), key=lambda x:x[1], reverse=False))
    return sorted_genres

def count_release_years(release_years):
    """
    Takes list of years in which movies have been released.
    Returns sorted dict with counts per year.
    """
    from collections import Counter
    years=sorted(release_years)
    counted_years=dict(Counter(years))
    return counted_years

def relative_distribution_years(release_years, counted_years):
    """
    Takes list of years in which movies have been released and sorted dict with counts per year.
    Returns dict with relative proportion (value) of year (key) compared to all releases of the dataset. 
    """
    relyears=dict()
    for key, value in counted_years.items():
        relel=(value/len(release_years))*100
        relyears[key]=relel
    return relyears

def collect_overviews(tmdb_info, container_type="list"):
    """
    Takes dict with movie id (key) and movie info (value) as positional parameter. 
    Takes container type as keyword parameter, in str format (options are list or dict, default=list).
    Returns either list with movie overviews or dict with movie ids (key) and movie overviews (value).
    """
    if container_type=="list":
        overviews=[]
        for key, value in tmdb_info.items():
            overview=value["overview"]
            overviews.append(overview)
    elif container_type=="dict":
        overviews=dict()
        for key, value in tmdb_info.items():
            overview=value["overview"]
            overviews[key]=overview
    return overviews

def clean_data(docs):
    """
    Takes list of strings, tokenizes them, removes punctuation, numbers and empty docs. Returns list of cleaned docs.
    """   
    import nltk
    list_tokens=[]
    for doc in docs:
        tokens=nltk.word_tokenize(doc)
        list_tokens.append(tokens)
    cl_docs=list()
    for tokens in list_tokens:
        cl_tokens=[]
        if tokens==[]:
            continue
        else:
            for token in tokens:
                if token.isalpha()==True:
                    token=token.lower()
                    cl_tokens.append(token)
                else:
                    continue
        cl_docs.append(cl_tokens)
    return cl_docs

def count_words(tokenized_docs):
    """
    Takes list of list of tokens. Counts total number of words and determines size of vocabulary. Returns number of total and unique words as tuple.
    """
    set_vocabulary=set()
    total_tokens=[]
    for el in tokenized_docs:
        wc=len(el)
        total_tokens.append(wc)
        [set_vocabulary.add(word) for word in el]
        total=sum(total_tokens)
        unique=len(set_vocabulary)
    return total, unique 

#Analysing data---------------------------

def train_model(tokenized_docs):
    """
    Takes list of list of tokens. Trains model using w2v module. Returns model.
    """
    from gensim.models import Word2Vec   
    model = Word2Vec(sentences=tokenized_docs, window=5, min_count=5, workers=4, epochs=5, sg=1)
    return model

def most_similar(model, keyword, number_of_similar_words=10):
    """
    Takes w2v model and keyword (str) as positional parameters.
    Takes desired number of similar words as keyword parameter (default=10).
    Returns dict with similar words as keys and their similarity scores as values.
    """
    similar_words=model.wv.most_similar(keyword, topn=number_of_similar_words)
    dict_words=dict()
    for el in similar_words:
        word, score=el
        dict_words[word]=str(score)
    return dict_words

#Visualising data-------------------------

# This function is based on the post by Joe Kington on Stackoverflow (see https://stackoverflow.com/a/15214551).
def plot_two_subsets_genres(subset_1_plot, subset_2_plot, genres_plot, label_1="label1", label_2="label2", x_label="xlabel", title=""):
    """
    Input:
        (pos) subset_1_plot: counts per genre for first subset (sorted)
        (pos) subset_2_plot: counts per genre for second subset (sorted)
        (pos) genres_plot: list of genres (sorted)
        (keyword) label_1: label first subset (default="label1")
        (keyword) label_2: label second subset (default="label2")
        (keyword) x_label: x-label (default="xlabel")
        (keyword) title: title of figure (default="")
        
    Plots horizontal bar chart with frequencies of genres of two subsets.
    """
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas
    df = pandas.DataFrame(dict(graph=genres_plot,
                               n=subset_1_plot, m=subset_2_plot))  
    ind = np.arange(len(df))
    width = 0.4
    fig, ax = plt.subplots(figsize=(15,10))
    ax.barh(ind, df.n, width, color='darkorange', label=label_1)
    ax.barh(ind + width, df.m, width, color='navy', label=label_2)
    ax.set(yticks=ind + width, yticklabels=df.graph, ylim=[2*width - 1, len(df)])
    ax.legend()
    plt.xticks(fontsize = 14)
    plt.yticks(fontsize = 14)
    plt.ylabel("Genres", fontsize = 18)
    plt.xlabel(x_label, fontsize = 18)
    plt.title("title")
    plt.tight_layout()
    plt.show()
    return

def plot_release_years(counted_years, max_ylim, title="", relative=True):
    """
    Takes sorted dict with counts per year and limit of y_axis as positional parameter.
    Takes title (default="") and relative distribution (default=True) as keyword parameters.
    Plots distribution of released movies per year.
    """
    import matplotlib.pyplot as plt
    plt.figure(figsize=(16,8))
    x=counted_years.keys()
    y=counted_years.values()
    plt.plot(x,y, color="navy", linewidth=2)
    plt.title(title, fontsize=20)
    plt.xlabel("Years", fontsize=18)
    if relative==True:
        plt.ylabel("Relative proportion of released movies in %", fontsize=18)
    else:
        plt.ylabel("Number of released movies", fontsize=18)        
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.ylim(0,max_ylim)
    plt.show()
    return

def plot_comparison_release_years(counted_years_subset, counted_years_total, name_subset, title=""):
    """
    Input:
        (pos) counted_years_subset: sorted dict with counts per year of subset
        (pos) counted_years_total: sorted dict with counts per year of entire dataset
        (pos) name_subset: name of subset (str)
        (keyword) title: title of figure (default="")
    Plots relative distribution of movie releases of subset compared to total number of released movies per year. 
    Plots mean proportion of released movies of subset compared to all released movies per year.
    """
    import matplotlib.pyplot as plt
    dict_relcounts=dict()
    for key, value in counted_years_subset.items():
        year=key
        count=value
        for key1, value1 in counted_years_total.items():
            if key1==year:
                rel_count=count/value1
                dict_relcounts[key1]=rel_count*100
            else:
                continue       
    fig, ax=plt.subplots(figsize=(16,8))
    x2=dict_relcounts.keys()
    y2=dict_relcounts.values()
    y_mean=sum(y2)/len(y2)
    y_meanlist=[]
    for i in range(1,132):
        y_meanlist.append(y_mean)
    plt.plot(x2,y2, color = "navy", label = f'Proportion of released {name_subset} movies')
    plt.plot(x2,y_meanlist, color="limegreen", label="Mean of proportions per year", linewidth=2, linestyle="--")
    plt.xticks(fontsize = 14)
    plt.yticks(fontsize = 14)
    ax.set_ylim(bottom=0)
    plt.ylabel("Proportion in %", fontsize = 18)
    plt.xlabel("Years", fontsize = 18)
    plt.title(title, fontsize=20)
    plt.tight_layout()
    plt.legend()   
    plt.show()
    return

def plot_rel_against_total(counted_years_subset, counted_years_total, years_subset, years_total, label1="label_subset", label2="label_total"):
    """
    Input:
        (pos) counted_years_subset: sorted dict with counts per year of subset
        (pos) counted_years_total: sorted dict with counts per year of entire dataset
        (pos) years_subset: list with years of subset
        (pos) years_total: list with years of entire dataset
        (keyword) label1: name of subset
        (keyword) label2: name of entire dataset
    Plots relative distribution of movie releases per year of subset and of entire dataset in one figure. 
    """
    import matplotlib.pyplot as plt
    relsubset=[]    
    for el in counted_years_subset.values():
        relel=(el/len(years_subset))*100
        relsubset.append(relel)     
    reltotal=[]
    for el in counted_years_total.values():
        relel=(el/len(years_total))*100
        reltotal.append(relel)
    x=counted_years_subset.keys()
    x1=counted_years_total.keys()
    fig, ax = plt.subplots(figsize=(16,8))  
    ax.plot(x,relsubset,color="navy", linewidth=2, label=label1)
    ax.plot(x1,reltotal, color="darkorange", linewidth=2, label=label2)   
    plt.xticks(fontsize = 14)
    plt.yticks(fontsize = 14)
    ax.set_ylim(bottom=0)
    plt.ylabel("Proportion in %", fontsize = 18)
    plt.xlabel("Years", fontsize = 18)
    plt.title("Relative distribution of released movies per dataset", fontsize=20)
    plt.tight_layout()
    plt.legend()
    plt.show()
    return

def graph_similar_words(model, word):
    """
    Takes filepath of model (w2v) and target word (str) as input. Returns visualisation of similar words.
    """  
    import matplotlib.pyplot as plt  
    import networkx as nx
    similar_words=model.wv.most_similar(word)
    list_words=[]
    for el in similar_words:
        simword, cos=el
        list_words.append(simword)    
    plt.figure(figsize=(6,6))
    G=nx.Graph()
    G.add_node(word)
    G.add_nodes_from(list_words)
    for el in list_words:
        G.add_edge(word,el)
    nx.draw(G, with_labels=True, edge_color="grey", width=0.7, node_size=300, node_color="darkorange", font_size=16, font_weight="bold", font_color='#000000')
    plt.tight_layout()
    plt.show()
    return 


