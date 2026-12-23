FROM alpine:3.23 AS build
RUN apk add --no-cache gcc musl-dev
COPY guestlist.c /
RUN gcc -O0 -static -o /guestlist /guestlist.c

FROM alpine:3.23
RUN apk add --no-cache socat
COPY --from=build /guestlist /app/guestlist
COPY flag.txt /app/flag.txt
USER nobody
# One process per player, at most 100 at once, each closed after a minute.
CMD ["socat", "TCP-LISTEN:9001,reuseaddr,fork,max-children=100", "EXEC:timeout 60 /app/guestlist"]
