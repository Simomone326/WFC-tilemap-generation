class Index_bitarray():
    def __init__(self, init_as_ones=True, bitnum = 8):
        self.integer = 0
        if init_as_ones:
            self.integer = 2**bitnum-1

    def add(self, index):
        self.integer = self.integer | 1<<index

    def remove(self, index):
        self.integer = self.integer & ~(1<<index)

    def is_index_1(self, index)->bool:
        mask = 1<<index
        return mask == (self.integer & mask)


    


    
        
                
