package main

import ("encoding/json"; "fmt"; "io"; "net/http"; "os"; "strings")

func main() {
	http.HandleFunc("/form", func(w http.ResponseWriter, r *http.Request) {
		a := r.FormValue("a") // swallows the error, as most code does
		out, _ := json.Marshal(map[string]any{"size": len(a), "keys": len(r.Form)})
		w.Header().Set("Content-Type", "application/json"); w.Write(out)
	})
	http.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		body, _ := io.Copy(io.Discard, r.Body)
		pad, n := 0, 0
		for k, v := range r.Header { k = strings.ToLower(k); if strings.HasPrefix(k, "x-pad") { pad += len(v[0]) }; if strings.HasPrefix(k, "x-n") { n++ } }
		out, _ := json.Marshal(map[string]any{"url": len(r.RequestURI), "x": len(r.Header.Get("X-Test")), "pad": pad, "n": n, "body": body})
		w.Header().Set("Content-Type", "application/json"); w.Write(out)
	})
	fmt.Println(http.ListenAndServe("127.0.0.1:"+os.Getenv("PORT"), nil))
}
