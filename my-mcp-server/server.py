from fastmcp import FastMCP
app = FastMCP("my-server")
@app.tool()
def greet(name: str) -> str:
    """Say hello to someone"""python
    return f"Hello, {name}!"

@app.tool()
def addnum(a,b) -> str:
    
    return f" The result ofadding {a} and {b} is, {a+b}!"

if __name__ == "__main__":
    app.run(transport="stdio")
 