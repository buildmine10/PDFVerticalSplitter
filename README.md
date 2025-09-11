# Overview
It lets you split really long single page pdfs into multiple smaller pages.

I made this tool to let me better print out the pages from a Remarkable tablet.

```
python splitter.py [input pdf path] [output pdf path] "page offset 1, page offset 2, ..." [Is letter paper or A4] [include alignment marks]
```

# Input pdf path
This is the file path to the input pdf. The first page of this PDF will be split into multiple pages.

# Output pdf path
This is the file path for the output pdf.

# Page offsets
Starting from the top of the page, the values in this list tell the program how far down (in terms of page lengths) to go before starting the next page.

So "0, 1, 1, 0.5" will output 4 pages. The first page starts at the start of the pdf. The second page starts 1 page length below the first page's starting location.
And the third starts is one page length below the second's starting location. But the fourth page starts only 0.5 page lengths below the start of page 3.

Additionally, this program prevents pdf content from showing up multiple times on different pages. So the list "0, 0.5" will create 2 pages. The first page starts at the top of the pdf, but only contains content going down half a page.
And the second page will then contain the content from that half way point up until a page's worth of content has been captured.

# Letter paper vs A4
Optional: By default true (letter paper)

If this parameter is true, then letter paper will be the sizing used as output.
If this parameter is false, then A4 paper will be the sizing used as output.

Since A4 paper is larger than letter paper, this affects how much content fits on one page.

If you in America, you probably use Letter paper for printing. This is the default option.

If you are in Europe, you probably use A4 paper.

# Alignment marks
Optional: By default false

Determining the page offsets to use is not always easy. The alignment marks add a ruler to the side of the pdf that show the percentage down the page. If you see that you want to add a new page that starts at the 85% mark of the last page, then adding a 0.85 to the page offset list will do that.

I would recommend you disable this in the final output.

