class Tracer:
    print("inside Tracer class")
    baggage=[]
    print("after init class attributes")

    def __init__(self):
        print("inside init method")

    print("end class calls")



print("outside tracer class")
Tracer()