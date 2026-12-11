---
layout: topic
title: Hierarchical clustering
permalink: /research/
research_index: true # the "Research" menu link opens this page
lede: >-
  Hierarchical clustering organizes data into a tree of nested clusters, from broad groups down to fine subgroups.
  My research asks what a good hierarchical clustering method should do, and which methods do it.
description: >-
  An overview of Daichi Kuroda's research on hierarchical clustering: an axiomatic view of the problem,
  and which linkage rules find every locally well-separated cluster.
topic: hierarchical-clustering # papers in _data/research.json with this topic are listed at the bottom

# Set to `false` to hide this page from the live site.
published: true
---

{% comment %}
HOW TO EDIT THIS PAGE (this comment is not shown on the site)
Same conventions as _pages/research/hierarchical-clustering.md. Each project has its own page;
this page only gives a short summary of each and links to it.
{% endcomment %}

## Clustering is everywhere

{% include research-figure.liquid src="/assets/img/research/clustering-at-work.svg" alt="Six small illustrations: a phylogenetic tree with colored clades, cells grouped into cell types, a network split into communities, a nearest-neighbor search that visits only the clusters closest to a query, images labelled by their cluster for self-supervised learning, and documents organized into a tree of clusters and summaries." caption="Clustering at work: on its own (top) and inside machine learning systems (bottom)." %}

Clustering is one of the most widely used tasks in machine learning and data analysis. On its own, it helps make sense of data, from grouping species into clades and cells into cell types to finding communities in networks. It is also a building block of larger machine learning systems: it speeds up nearest-neighbor search (Jégou et al., 2011; Johnson et al., 2019), provides pseudo-labels for self-supervised learning (Caron et al., 2018, 2020), and organizes documents for retrieval by language models (Sarthi et al., 2024).

## Why hierarchies

Most clustering methods return a single grouping of the data. Hierarchical clustering goes further: it organizes the data into a tree of nested clusters, with broad groups at the top and finer subgroups below (Figure 1). It does not require choosing the number of clusters in advance, and it shows the data at every resolution at once. Several of the examples above are hierarchical by nature: species form a tree of clades, and retrieval systems for language models organize documents into a tree of clusters.

{% include research-figure.liquid src="/assets/img/research/hierarchy-example.svg" alt="Points grouped into nested clusters A and B, and the corresponding tree in which A splits into two sub-clusters and B into three." caption="**Figure 1.** A hierarchical clustering. (a) Nested clusters: A and B, each made of smaller clusters. (b) The corresponding tree. The three sub-clusters of B merge at the same level, so the tree need not be binary." %}

There are many hierarchical clustering methods, however, and they build different trees from the same data. Which one should we use, and what would it even mean for a tree to be right? My collaborators and I approach these questions in two projects.

## Is hierarchical clustering well-posed?

Flat clustering is not: Kleinberg proposed three seemingly natural requirements and proved that no clustering method can satisfy all of them at once. We show that hierarchical versions of these requirements can all be satisfied, by infinitely many methods. None of these methods is the best one, and on some data they find clusters that cannot belong to the same tree. Yet they all contain a common backbone of well-separated clusters, and they differ only in how much structure they reveal beyond it (Figure 2).

{% include research-figure.liquid src="/assets/img/research/backbone.svg" alt="Four panels: data with two well-separated groups A and B, the backbone tree, and two admissible trees that group the middle sub-group of B differently." caption="**Figure 2.** Schematic illustration. (a) Data with two well-separated groups, A and B. (b) The backbone: the clusters that are well separated from the rest of the data. Admissible methods contain them once the separation is large enough. (c, d) Beyond the backbone, admissible methods may disagree: here one groups B2 with B1, the other B2 with B3." %}

[Read more: Axioms for hierarchical clustering →](/research/hierarchical-clustering/)
{: .read-more}

## Which linkage rule should we use?

Our second project takes a different approach. Instead of starting from requirements on clustering methods, as in the first project, we start from the clusters themselves. A cluster is *locally well separated* if each of its points is closer to every other point of the cluster than to any point outside it. This starting point is more constrained, since not every meaningful cluster passes the test. But the clusters that do pass are clearly supported by the data, so a good method should find all of them.

We use this test to compare the variants of linkage, the most popular hierarchical clustering method, which build different trees from the same data. We characterize exactly which variants are guaranteed to find every locally well-separated cluster: single, complete and average linkage are; Ward's, centroid and median linkage are not. So the tree built by any guaranteed variant contains every locally well-separated cluster. To recover them, we simply remove the other clusters from the tree (Figure 3).

{% include research-figure.liquid src="/assets/img/research/pruning.svg" alt="Three panels: the single linkage tree and the average and complete linkage tree of four points, each with a crossed-out cluster, and the common tree obtained after pruning." caption="**Figure 3.** Two linkage rules build different trees from the same four points (a, b). After the clusters that are not locally well separated are pruned, both give the same tree (c), made of all the locally well-separated clusters." %}

[Read more: Linkage rules and well-separated clusters →](/research/linkage/)
{: .read-more}

## A common picture

The two projects start from different points: the first from requirements on methods, the second from a requirement on clusters. Surprisingly, they end up asking for almost the same thing. The axioms force every admissible method to keep the clusters that are clearly *well separated*, in which every dissimilarity inside the cluster is smaller than every dissimilarity from the cluster to the rest of the data. The second project requires linkage to find every *locally* well-separated cluster, in which each point is closer to every other member than to any point outside. This is a slightly weaker condition. In fact, the hierarchy of all locally well-separated clusters is itself one of the methods that satisfy all the axioms. So, in both projects, there is no single right tree, but there is a part of the tree that every good method should get right: the clusters that stand clearly apart from the rest of the data. Beyond them, methods may differ, and the choice can be left to the task at hand.

## References

- M. Caron, P. Bojanowski, A. Joulin, and M. Douze. Deep clustering for unsupervised learning of visual features. _ECCV_, 2018.
- M. Caron, I. Misra, J. Mairal, P. Goyal, P. Bojanowski, and A. Joulin. Unsupervised learning of visual features by contrasting cluster assignments. _NeurIPS_, 2020.
- H. Jégou, M. Douze, and C. Schmid. Product quantization for nearest neighbor search. _IEEE Transactions on Pattern Analysis and Machine Intelligence_, 2011.
- J. Johnson, M. Douze, and H. Jégou. Billion-scale similarity search with GPUs. _IEEE Transactions on Big Data_, 2019.
- P. Sarthi, S. Abdullah, A. Tuli, S. Khanna, A. Goldie, and C. D. Manning. RAPTOR: Recursive abstractive processing for tree-organized retrieval. _ICLR_, 2024.
