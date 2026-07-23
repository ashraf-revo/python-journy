from typing import List
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:

        # sort by start of interval x[0]
        # define a result of list init with interval 0
        # for other intervals check if they overlapping with top merge and update top



        def is_overlapping(x:List[int],y:List[int])->bool:
            if y[0]<=x[1] or y[1]<=x[1]:
                return True
            return False

        def merge_intervals(x:List[int],y:List[int]):
            start=min([x[0],y[0]])
            end=max([x[1],y[1]])
            merged=[start,end]
            print(merged)
            return merged

        intervals.sort(key=lambda x: x[0])
        current = intervals[0]
        result = []


        for i in range(len(intervals)):
            if is_overlapping(current,intervals[i]):
                current=merge_intervals(current,intervals[i])
            else:
                result.append(current)
                current= intervals[i]


        return result