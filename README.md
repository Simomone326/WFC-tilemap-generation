# WFC-tilemap-generation
Wave function collapse (WFC) algorithm to generate a town

![WFC Simulation Demo](assets/demo.gif)

```text
WFC-town-generation
│   LICENSE
│   README.md
│   requirements.txt
│
├───assets
│   │   demo.gif
│   │
│   └───tiles
│           cross.JPEG
│           factory.JPEG
│           grass.JPEG
│           house.JPEG
│           road.JPEG
│           shop.JPEG
│           tcross.JPEG
│           turn.JPEG
│
├───config
│       tiles_config.json
│
└───src
        engine.py
        Index_bitarray.py
        main.py     <------------ LAUNCH THIS TO START THE PROGRAM
        Tilemap.py
        WFC.py
```

**Controls**

Start by launching main.py
  
zoom with the mouse wheel, pan by clicking and dragging while holding 

**Algorithm explanation**:

*summary: Find cell with lowest Shannon entropy -> collapse that cell into one of its candidate tiles -> propagate to nearby cells, removing candidate tiles no
longer eligible and updating their weight*
  
I used the simple tiled model, which is the original WFC variation that the creator of the algorithm implemented. There are also other variations of the algorithm,
for example it's possible to generate the tiles from a sample image instead of manually drawing them. 
the algorithm starts by creating a grid in which everycell is in a superposition such that it could be anytile. 
the first step is "collapsing" the cell with the lowestshannon entropy, which is the sum, for every candidatetile i that the cell might become,
of -p_i*log2(p_i), where p_i is the weight of i / thetotal weight of all the tiles. 
Only the tiles that are candidates for the cell tocollapse into are counted. The weight of a tile isdefined for each tile and represents how often that tile
will appear. In case of ties, the first cell with thetying Shannon entropy that was considered will beselected, but it's easy to randomize

The next step is to iteratively "propagate" thecollapse to nearby cells: each tile has a list ofpossible neighbours in each of the cardinal directions.If a
cell collapses, then the adjacent cells will have lesscandidate tiles, and so might their adjacent cellsuntil no change occurs. The weight is recalculated for
each of these cells.
(As explained in a comment in WFC.py, there exists anoptimization to calculate the weight in O(1), but giventhe small scale of the project the improvements
in performance are non-significant)

Those two steps are repeated until every cell has collapsed into a tile

**Data structure explanation**

*tiles json*:

The json file describes, for each tile:
-The name of the file the image is stored in  
-The possible rotations of that image: a new tile is generated for each rotation. So an image with two elements in "rotations"  will generate two tiles  
-the weight of the tile  
-the sockets of the tile: if tile A and tile B share at least one socket in a shared border (e.g. north-south), then they can be neighbours  
  
*Index bitarray*

 The lists of tiles related to a cell are saved as a single integer: the binary representation of the number is read as a list of booleans while the tiles are saved only once in a list (tiles_list). If the bit at index i is 1, then the tile at index i of tiles_list is stored in the bitarray. This makes saving the tiles in a superposition or the neighbour candidates occupy less memory

  
