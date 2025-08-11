import sys
import pdb
import os
import csv
#import json
import numpy as np
from datetime import datetime
import pickle
import string

# from utils import nameMatch, findBestMatch, combineListsSupRef
from modules.nameMatch import nameMatch, findBestMatch, combineListsSupRef
from modules.logger import GoogleLog
googleLog = GoogleLog(sheetName="logs", tabName="supRefFinder")
# googleLog.log("Running indexUtils", sheetName="logs", tabName="supRefFinder")


#import pinecone
#from pinecone import Pinecone, ServerlessSpec
from pinecone import Pinecone, ServerlessSpec
pc = Pinecone(api_key=os.environ["PINECONE_API_KEY"])

# code to create vector from supplierBookingRef
alphabet = string.ascii_uppercase + string.digits
char_to_idx = {char: idx for idx, char in enumerate(alphabet)}
embedding_dim = 32
np.random.seed(42)
char_embeddings = np.random.rand(len(alphabet), embedding_dim)

def embedCode(code: str):
    vectors = []
    for char in code.upper():
        if char in char_to_idx:
            vectors.append(char_embeddings[char_to_idx[char]])
    if vectors:
        return np.mean(vectors, axis=0)
    else:
        return np.zeros(embedding_dim)

  