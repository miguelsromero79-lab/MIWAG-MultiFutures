# R owns RDS deserialization; export supported atomic columns without rounding.
args <- commandArgs(trailingOnly = TRUE)
data <- readRDS(args[1])
if (!is.data.frame(data)) stop("RDS must contain a data frame")
types <- vapply(data, typeof, "")
supported <- c("character", "integer", "double", "logical")
if (any(!types %in% supported) || any(vapply(data, is.object, FALSE))) {
    stop("RDS contains unsupported column classes; an explicit conversion is needed")
}
write.csv(data.frame(name = names(data), type = types), args[3], row.names = FALSE)
for (i in seq_along(data)) {
    if (types[i] == "double") {
        missing <- is.na(data[[i]])
        data[[i]] <- sprintf("%.17g", data[[i]])
        data[[i]][missing] <- NA
    }
}
write.table(data, args[2], sep = ",", row.names = FALSE, col.names = TRUE,
            quote = TRUE, qmethod = "double", na = args[4], fileEncoding = "UTF-8")
