package main

import ("fmt"; "io"; "net/http"; "os")

func main() {
	r, err := http.Get(os.Args[1])
	if err != nil { fmt.Println("FAIL", err); return }
	b, _ := io.ReadAll(r.Body)
	fmt.Println("GOT", r.StatusCode, len(r.Header.Get("X-Big")), len(r.Header), len(b))
}
