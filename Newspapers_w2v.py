# -*- coding: utf-8 -*-
"""
Created on Thu Aug 27 16:34:17 2026

@author: lisa
"""

#Collecting and processing data---------------

def load_model(filepath):
    """
    Loads a model that is not stored as a full word2vec model, but as keyed vectors, in binary format. Takes filepath as input and returns loaded model using Gensim. 
    """
    from gensim.models import KeyedVectors
    wv=KeyedVectors.load_word2vec_format(filepath, binary=True)
    return wv

def collect_loaded_models(filepaths_models):
    """
    Takes list of filepaths of w2v models as input. Returns dict with name of model as key and loaded model as value.
    """
    loaded_models=dict()
    for el in filepaths_models:
        name=el.split("\\")[1][:-4]
        model=load_model(el)
        loaded_models[name]=model
    return loaded_models

def collect_vocab(filedir):
    """
    Takes file directory where .w2v documents are stored. 
    Returns dict with model name as key and dict with words and frequencies as value.
    """
    import glob
    dict_vocab=dict()
    for filename in glob.glob(filedir+"\\*vocab.w2v"):
        name_model=filename.split("\\")[1][:-10]
        with open(filename,"r", encoding="utf-8") as infile:
            content=infile.read()
        dict_words=dict()
        words=content.split("\n")
        for word in words:
            if len(word)>1:
                info=word.split(" ")
                w=info[0]
                n=int(info[1])
                dict_words[w]=n
            else:
                continue
        dict_vocab[name_model]=dict_words
    return dict_vocab

def vocab_model(list_of_models):
    """
    Takes list of filepaths of w2v models as input. Returns dict of model and size of vocabulary in number of words.
    """
    dict_vocab_num=dict()
    for model in list_of_models:
        wv=load_model(model)
        name=model.split("\\")[1][:-4]
        num=len(wv)
        dict_vocab_num[name]=num
    return dict_vocab_num

#Analysing data----------------

def vocab_size(dict_vocab):
    """
    Takes dict with vocab per model as input. Returns dict with total number of words and number of unique words per model. 
    """
    dict_size=dict()
    for name, d in dict_vocab.items():
        freq_per_mod=[]
        for word, freq in d.items():
            freq_per_mod.append(freq)
        sum_freqs=sum(freq_per_mod)
        unique_words=len(d)
        dict_size[name]=(sum_freqs, unique_words)
    return dict_size

def distance_words(loaded_model, word1, word2):
    """
    For a loaded w2v model and two given words, cosine similarity score calculated. 
    """
    distance=loaded_model.similarity(word1,word2)
    return distance

def compare_words(target_word, list_words, models):
    """
    Takes target word, list of words to compare to target words, and dict with loaded models (key: model name; value: loaded model) as input.
    Calculates similarity score for all combinations per model.
    Returns dict with words that have been compared as keys and dict with model name and similarity score as values. 
    """
    dict_similarities=dict()
    for el in list_words:
        dict_per_word=dict()
        for name, model in models.items():
            if el in model:
                distance=distance_words(model, target_word, el)
                dict_per_word[name]=distance
            else:
                dict_per_word[name]=f"{el} not present in model"
        dict_similarities[f"{target_word} & {el}"]=dict_per_word
    return dict_similarities

def most_similar(dict_loaded_models, keyword, number_of_similar_words=10):
    """
    Takes dict with model names (keys) and loaded models (values), and keyword (str) as positional parameters.
    Takes desired number of similar words as keyword parameter (default=10).
    Returns dict with model name as key and similar words + similarity score as value (dict).
    """
    dict_similar_words=dict()
    for name, model in dict_loaded_models.items():
        similar_words=model.most_similar(keyword, topn=number_of_similar_words)
        dict_words=dict()
        for el in similar_words:
            word, score=el
            dict_words[word]=str(score)
        dict_similar_words[name]=dict_words
    return dict_similar_words

def order_mostsim(loaded_model, target_word, vocab_size):
    """
    Takes loaded model, target word and vocabulary size of the model as input. 
    Returns list with all words in vocabulary of model in order of similarity to target word (high to low) (dict).
    """
    dict_list=dict()
    num=0
    mostsim=loaded_model.most_similar(target_word,topn=vocab_size)
    for word, score in mostsim:
        num+=1
        dict_list[num]=word
    return dict_list

def rel_frequency(target_word, dict_vocab):
    """
    Takes target_word (str) and dict with vocab sizes as input. 
    Returns relative frequency of target word per model.
    """
    dict_size=vocab_size(dict_vocab)
    dict_rel_freq=dict()
    for k,v in dict_size.items():
        name=k
        total, unique = v
        for word, freq in dict_vocab[name].items():   
            if word==target_word:
                target_freq=freq
        rel_freq=target_freq/total
        dict_rel_freq[name]=rel_freq
    return dict_rel_freq

#Visualising data--------------

def plot_compare_words(dict_similarities, word1, word2, ymin=0, ymax=1):
    """
    Takes dict with similarity scores for two given words over time as positional parameters. 
    Takes minimum y-value (default=0) and maximum y-value (default=1) as keyword parameters.
    Plots figure with similarity scores over time for two given words. 
    """
    import matplotlib.pyplot as plt
    dict_w1_w2=dict_similarities[f"{word1} & {word2}"]
    nrc=[]
    parool=[]
    telegraaf=[]
    trouw=[]
    volkskrant=[]
    vrijevolk=[]
    for k,v in dict_w1_w2.items():
        if "nrc" in k:
            nrc.append(v)
        elif "parool" in k:
            parool.append(v)
        elif "telegraaf" in k:
            telegraaf.append(v)
        elif "trouw" in k:
            trouw.append(v)
        elif "vk" in k:
            volkskrant.append(v)
        elif "vv" in k:
            vrijevolk.append(v)    
    plt.figure(figsize=(5,5))
    x=["1950s", "1960s", "1970s", "1980s"]
    plt.plot(x,nrc, marker="o", linestyle="dashed", label="NRC", linewidth=0.5)
    plt.plot(x,parool, marker="o", linestyle="dashed", label="Het Parool", linewidth=0.5)
    plt.plot(x,telegraaf, marker="o", linestyle="dashed", label="De Telegraaf", linewidth=0.5)
    plt.plot(x,trouw, marker="o", linestyle="dashed", label="Trouw", linewidth=0.5)
    plt.plot(x,volkskrant, marker="o", linestyle="dashed", label="de Volkskrant", linewidth=0.5)
    plt.plot(x,vrijevolk, marker="o", linestyle="dashed", label="Het Vrije Volk", linewidth=0.5)
    plt.xlabel("Decades", fontsize=12)
    plt.ylabel("Similarity ranking", fontsize=12)
    plt.title(f'"{word1}" and "{word2}"', fontsize=12)
    plt.legend()
    plt.tight_layout()
    plt.show()
    return










    
        

  



    


















      
            

    




    
        
        


