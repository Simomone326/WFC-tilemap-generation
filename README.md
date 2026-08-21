# WFC-town-generation
Wave function collapse (WFC) algorithm to generate a town

![WFC Simulation Demo](assets/demo.gif)

**Algorithm explanation**:

  *summary: Find cell with lowest Shannon entropy -> collapse that cell into one of its candidate tiles -> propagate to nearby cells, removing candidate tiles no
  longer eligible and updating their weight*
  
  I used the simple tiled model, which is the original WFC variation that the creator of the algorithm implemented. There are also other variations of the algorithm,
  for example it's possible to generate the tiles from a sample image instead of manually drawing them. 
  the algorithm starts by creating a grid in which every cell is in a superposition such that it could be any tile. 
  the first step is "collapsing" the cell with the lowest shannon entropy, which is the sum, for every candidate tile i that the cell might become,
  of -p_i*log2(p_i), where p_i is the weight of i / the total weight of all the tiles. 
  Only the tiles that are candidates for the cell to collapse into are counted. The weight of a tile is defined for each tile and represents how often that tile
  will appear. In case of ties, the first cell with the tying Shannon entropy that was considered will be selected, but it's easy to randomize
  
  The next step is to iteratively "propagate" the collapse to nearby cells: each tile has a list of possible neighbours in each of the cardinal directions. If a
  cell collapses, then the adjacent cells will have less candidate tiles, and so might their adjacent cells until no change occurs. The weight is recalculated for
  each of these cells.
  (As explained in a comment in WFC.py, there exists an optimization to calculate the weight in O(1), but given the small scale of the project the improvements
  in performance are non-significant)

  Those two steps are repeated until every cell has collapsed into a tile

**Data structure explanation**
*tiles json*:
  The json file describes, for each tile:
  -The name of the file the image is stored in
  -How much the original image is rotated (for example there are 4 different turn tiles that are just symmetries of the same jpeg)
  -The weight of the tile
  -A list of possible neighbour for each of the cardinal directions
  -While this is simple to implement for small projects, it's hard to scale as inserting a tile requires modifying all of the
  other neighbours plus and creating new tiles for eventual symmetries. The standard approach would be to use sockets: for each cardinal direction, instead of writing all the possible neighbouring tiles, a list of sockets is written, and two tiles can be neighbours if the shared border would have at least one equal socket. This makes it easier to scale up as possible neighbours are computed automatically
*Index bitarray*
    The lists of tiles related to a cell are saved as a single integer: the binary representation of the number is read as a list of booleans while the tiles are saved only once in a list (tiles_list). If the bit at index i is 1, then the tile at index i of tiles_list is stored in the bitarray. This makes saving the tiles in a superposition or the neighbour candidates occupy less memory

  